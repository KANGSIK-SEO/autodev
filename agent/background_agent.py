"""Background Coding Agent — Devin/Agent Smith 스타일.

흐름: 이슈 감지 → 리포 분석 → 계획 수립 → 코드+테스트 생성 → 자가 검증 → PR
"""

import base64
import contextlib
import json
import os
import subprocess
import tempfile
import textwrap
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from pathlib import Path

import requests

# ── 설정 ─────────────────────────────────────────────────────────────────────

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "")
UPSTAGE_API_KEY = os.environ.get("UPSTAGE_API_KEY", "")
REPO = os.environ.get("GITHUB_REPO", "KANGSIK-SEO/autodev")
MAX_WORKERS = int(os.environ.get("AGENT_WORKERS", "3"))  # 병렬 이슈 처리 수
MAX_RETRIES = 2  # 테스트 실패 시 재시도

GH = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github.v3+json",
}


# ── 로그 ─────────────────────────────────────────────────────────────────────


def log(issue_num: int | str, msg: str):
    """로그 한 줄을 화면에 찍고 logs/issue_<번호>.log에도 덧붙인다."""
    ts = datetime.utcnow().strftime("%H:%M:%S")
    line = f"[{ts}][#{issue_num}] {msg}"
    print(line)
    Path("logs").mkdir(exist_ok=True)
    with open(f"logs/issue_{issue_num}.log", "a") as f:
        f.write(line + "\n")


# ── GitHub API helpers ──────────────────────────────────────────────────────


def gh_get(path: str, **params):
    """GitHub API에 GET 요청을 보내고 JSON을 반환한다."""
    r = requests.get(
        f"https://api.github.com{path}", headers=GH, params=params
    )
    r.raise_for_status()
    return r.json()


def gh_post(path: str, body: dict):
    """GitHub API에 POST 요청을 보내고 JSON을 반환한다."""
    r = requests.post(f"https://api.github.com{path}", headers=GH, json=body)
    r.raise_for_status()
    return r.json()


def gh_put(path: str, body: dict):
    """GitHub API에 PUT 요청을 보내고 JSON을 반환한다."""
    r = requests.put(f"https://api.github.com{path}", headers=GH, json=body)
    r.raise_for_status()
    return r.json()


# ── STEP 1: 이슈 수집 ────────────────────────────────────────────────────────


def fetch_issues(limit: int = 5) -> list[dict]:
    """아직 처리하지 않은 열린 이슈만 골라 반환한다."""
    issues = gh_get(f"/repos/{REPO}/issues", state="open", per_page=limit)
    # PR이 아닌 것, 이미 처리 중이거나(bot-processing) 끝난 것(bot-done)은 제외
    skip_labels = {"bot-processing", "bot-done"}
    return [
        i
        for i in issues
        if "pull_request" not in i
        and not skip_labels & {label["name"] for label in i.get("labels", [])}
    ]


# ── STEP 2: 리포 구조 파악 (백그라운드형 핵심) ───────────────────────────────


def read_repo_context(max_files: int = 20) -> str:
    """리포의 파일 목록 + 핵심 파일 내용을 요약한다.

    에이전트가 '어떤 프로젝트인지' 파악하고 기존 코드 스타일에 맞게 작성.
    """
    try:
        tree = gh_get(f"/repos/{REPO}/git/trees/HEAD", recursive=1)
        files = [
            f["path"]
            for f in tree.get("tree", [])
            if f["type"] == "blob"
            and f["path"].endswith((".py", ".js", ".ts", ".go", ".java"))
            and not f["path"].startswith(
                ("node_modules", ".git", "venv", "__pycache__")
            )
        ][:max_files]

        context_parts = [
            f"=== Repo: {REPO} ===",
            f"Files: {', '.join(files[:30])}\n",
        ]

        # 핵심 파일 내용 읽기 (최대 5개)
        for fpath in files[:5]:
            try:
                data = gh_get(f"/repos/{REPO}/contents/{fpath}")
                content = base64.b64decode(data["content"]).decode(
                    errors="replace"
                )
                context_parts.append(f"--- {fpath} ---\n{content[:800]}\n")
            except Exception:
                pass

        return "\n".join(context_parts)
    except Exception as e:
        return f"(repo context unavailable: {e})"


# ── STEP 3: AI — 계획 수립 ───────────────────────────────────────────────────


def plan_solution(
    issue_title: str, issue_body: str, repo_context: str
) -> dict:
    """코드 바로 생성 X → 먼저 계획(파일명, 접근법, 테스트 방법)을 수립."""
    prompt = f"""
You are a senior engineer. Analyze this GitHub issue and produce a JSON plan.

REPO CONTEXT:
{repo_context[:2000]}

ISSUE: {issue_title}
{issue_body}

If, and only if, the issue explicitly describes a resource ceiling the solution
must respect while running (e.g. "128MB 넘으면 안 됨", "메모리 누수 없이",
"CPU 50% 이하 유지"), fill resource_limits with that number. Otherwise leave
every field in resource_limits null — most issues do NOT need this.

Return ONLY valid JSON (no markdown):
{{
  "filename": "solutions/issue_N.py",
  "approach": "one sentence plan",
  "test_cases": ["test case 1", "test case 2"],
  "complexity": "low|medium|high",
  "resource_limits": {{"memory_mb": null, "cpu_pct": null, "max_seconds": null}}
}}
"""  # noqa: E501
    raw = _llm(prompt, temperature=0.1)
    # JSON 파싱 (마크다운 fence 제거)
    # strip("`json")은 양끝에서 `, j, s, o, n 글자를 모두 지운다
    raw = raw.strip().strip("`json").strip("`").strip()
    try:
        plan = json.loads(raw)
    except json.JSONDecodeError:
        plan = {
            "filename": "solutions/issue_unknown.py",
            "approach": raw,
            "test_cases": [],
            "complexity": "medium",
        }
    plan.setdefault("resource_limits", {})
    return plan


# ── STEP 4: AI — 코드 + 테스트 생성 ─────────────────────────────────────────


def generate_code_and_tests(
    issue_num: int,
    issue_title: str,
    issue_body: str,
    plan: dict,
    repo_context: str,
    prior_error: str = "",
) -> tuple[str, str]:
    """코드와 테스트를 생성한다.

    실패 시 prior_error를 넘겨서 재시도 → 자가 수정 루프.
    """
    retry_hint = (
        f"\nPREVIOUS ATTEMPT FAILED:\n{prior_error}\nFix that error."
        if prior_error
        else ""
    )
    limits = plan.get("resource_limits") or {}
    has_resource_check = any(v is not None for v in limits.values())

    resource_rule = ""
    if has_resource_check:
        resource_rule = f"""
- This solution is ALSO measured while actually running as a script, under
  these limits: {limits}. Structure it as testable functions (so pytest can
  call them directly and cheaply, without doing the full heavy work) PLUS a
  `if __name__ == "__main__":` block that performs the real work end-to-end
  by calling those functions. Running `python issue_{issue_num}.py` directly
  must stay within the stated limits (e.g. don't keep unbounded lists/caches
  growing — release or cap them). Importing the module must NOT trigger the
  heavy work, only define it."""

    code_prompt = f"""
You are a senior engineer. Write Python code for this issue.
Match the style of the existing repo.

REPO CONTEXT:
{repo_context[:1500]}

ISSUE #{issue_num}: {issue_title}
{issue_body}

PLAN: {plan.get("approach", "")}
{retry_hint}

Rules:
- Return ONLY raw Python code, no markdown fences
- Include all necessary imports
- Define the functionality under the name the issue actually asks for
  (e.g. if the issue wants a function called `add`, define `add`, not `main`)
- Keep it under 100 lines{resource_rule}
"""

    resource_test_note = (
        "\nNote: this module may also contain an `if __name__ == "
        '"__main__":` '
        f"block that does heavier work under a resource limit ({limits}) — "
        "that "
        f"block is checked separately by actually running the script, not by "
        "these tests. Just test the functions "
        "directly, with small/cheap inputs."
        if has_resource_check
        else ""
    )
    test_prompt = f"""
Write pytest tests for the solution module at solutions/issue_{issue_num}.py.
Issue: {issue_title}
Test cases to cover: {plan.get("test_cases", [])}

Import the solution at the top of the test file EXACTLY like this, then call
whatever functions it defines as attributes of `solution` (e.g. solution.add(2, 3)):
    from solutions import issue_{issue_num} as solution

Do not use any other import style, and do not assume a function named `main`
unless the issue explicitly asks for one.
{resource_test_note}

Return ONLY raw Python code. Use pytest. No markdown fences.
"""  # noqa: E501

    code = _llm(code_prompt, temperature=0.2)
    tests = _llm(test_prompt, temperature=0.1)
    return code, tests


# ── STEP 5: 로컬 테스트 실행 (자가 검증) ────────────────────────────────────


def run_tests_locally(
    issue_num: int, code: str, tests: str
) -> tuple[bool, str]:
    """임시 디렉토리에서 pytest 실행 → 통과 여부 + 에러 메시지 반환."""
    with tempfile.TemporaryDirectory() as tmpdir:
        sol_dir = Path(tmpdir) / "solutions"
        sol_dir.mkdir()
        (sol_dir / "__init__.py").write_text("")
        (sol_dir / f"issue_{issue_num}.py").write_text(code)
        (Path(tmpdir) / f"test_issue_{issue_num}.py").write_text(tests)

        result = subprocess.run(
            [
                "python",
                "-m",
                "pytest",
                f"test_issue_{issue_num}.py",
                "-v",
                "--tb=short",
            ],
            cwd=tmpdir,
            capture_output=True,
            text=True,
            timeout=30,
        )
        passed = result.returncode == 0
        output = result.stdout[-1500:] + result.stderr[-500:]
        return passed, output


# ── STEP 5b: 리소스 임계치 검증 (실제 실행 중 메모리/CPU 관측) ───────────────
#
# "한도를 설정하고, 그 이상이면 코드에 이상이 있다고 본다" 를 코드로 구현한 것.
# /proc 을 직접 읽는 이유: 이 워크플로는 ubuntu-latest(Linux) 러너에서만 돌고,
# 별도 의존성(psutil 등) 없이 동작해야 해서.


def _read_rss_mb(pid: int) -> float:
    """프로세스가 지금 쓰는 실제 메모리(RSS)를 MB로 읽는다."""
    with open(f"/proc/{pid}/status") as f:
        for line in f:
            if line.startswith("VmRSS:"):
                return int(line.split()[1]) / 1024  # kB -> MB
    return 0.0


def _read_cpu_ticks(pid: int) -> int:
    """프로세스가 지금까지 쓴 CPU 시간을 틱 단위로 읽는다."""
    with open(f"/proc/{pid}/stat") as f:
        parts = f.read().split()
    return int(parts[13]) + int(parts[14])  # utime + stime


_CLOCK_TICKS = os.sysconf("SC_CLK_TCK")

# 이슈별 한도와는 별개로, 폴링이 따라잡기 전에 생성된 코드가 CI 러너 자체를
# 통째로 OOM 시키는 것만 막는 절대 안전망. 이슈가 요청한 숫자(예: 50MB)에
# 딱 맞춰 걸면 python3 인터프리터의 기본 가상메모리 사용량(보통 100MB+)
# 때문에 "정상" 코드까지 즉시 죽어버려서, 일부러 넉넉하게 잡는다.
_HARD_MEM_CEILING_MB = 2048


def _apply_hard_memory_ceiling():
    """자식 프로세스의 메모리에 절대 상한을 건다.

    subprocess의 preexec_fn으로 전달 — 반드시 함수 자체를 넘겨야 하며
    호출 결과(None)를 넘기면 자식 프로세스에 아무 제한도 걸리지 않는다.
    """
    try:
        import resource as _resource

        cap = _HARD_MEM_CEILING_MB * 1024 * 1024
        _resource.setrlimit(_resource.RLIMIT_AS, (cap, cap))
    except (ValueError, OSError):
        pass


def _find_limit_violation(
    peak_rss: float, mem_limit, peak_cpu: float, cpu_limit
) -> str:
    """메모리나 CPU가 한도를 넘었으면 이유를, 아니면 빈 문자열을 반환한다."""
    if mem_limit is not None and peak_rss > mem_limit:
        return (
            f"메모리 임계치 초과: RSS {peak_rss:.1f}MB > "
            f"한도 {mem_limit}MB — 코드 결함(누수)으로 간주하고 종료"
        )
    if cpu_limit is not None and peak_cpu > cpu_limit:
        return (
            f"CPU 임계치 초과: {peak_cpu:.1f}% > "
            f"한도 {cpu_limit}% — 코드 결함으로 간주하고 종료"
        )
    return ""


def check_resource_usage(
    issue_num: int, code: str, limits: dict, poll_interval: float = 0.2
) -> tuple[bool, str]:
    """생성된 코드를 실제로 실행하면서 RSS/CPU를 주기적으로 관측한다.

    `python issue_N.py`로 실행하고, limits(memory_mb/cpu_pct)를 넘는 순간
    즉시 종료하고 "코드 결함"으로 판정 — 사람이 한 번 보고 나서가 아니라,
    넘는 순간 바로 실패 처리한다.
    """
    mem_limit = limits.get("memory_mb")
    cpu_limit = limits.get("cpu_pct")
    max_seconds = limits.get("max_seconds") or 30

    with tempfile.TemporaryDirectory() as tmpdir:
        script = Path(tmpdir) / f"issue_{issue_num}.py"
        script.write_text(code)

        proc = subprocess.Popen(
            ["python3", script.name],
            cwd=tmpdir,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            preexec_fn=_apply_hard_memory_ceiling,
        )
        start = time.monotonic()
        peak_rss = 0.0
        peak_cpu = 0.0
        last_ticks, last_t = None, start

        try:
            while proc.poll() is None:
                elapsed = time.monotonic() - start
                if elapsed > max_seconds:
                    proc.kill()
                    return False, (
                        f"timeout: {max_seconds}s 넘도록 끝나지 않음 "
                        f"(peak RSS={peak_rss:.1f}MB) — 코드 결함으로 간주"
                    )

                try:
                    peak_rss = max(peak_rss, _read_rss_mb(proc.pid))
                    if cpu_limit is not None:
                        ticks = _read_cpu_ticks(proc.pid)
                        now = time.monotonic()
                        if last_ticks is not None and now > last_t:
                            cpu_pct = (
                                (ticks - last_ticks)
                                / _CLOCK_TICKS
                                / (now - last_t)
                                * 100
                            )
                            peak_cpu = max(peak_cpu, cpu_pct)
                        last_ticks, last_t = ticks, now
                except (FileNotFoundError, ProcessLookupError):
                    break  # 측정 사이에 프로세스가 이미 종료됨

                violation = _find_limit_violation(
                    peak_rss, mem_limit, peak_cpu, cpu_limit
                )
                if violation:
                    proc.kill()
                    return False, violation

                time.sleep(poll_interval)
        finally:
            if proc.poll() is None:
                proc.kill()

        stdout, stderr = proc.communicate(timeout=5)
        if proc.returncode not in (0, None):
            return (
                False,
                (
                    "프로세스가 비정상 "
                    f"종료(code={proc.returncode})\n{stderr[-1000:]}"
                ),
            )

        summary = f"peak RSS={peak_rss:.1f}MB"
        if cpu_limit is not None:
            summary += f", peak CPU={peak_cpu:.1f}%"
        return True, f"리소스 검증 통과 ({summary}, limits={limits})"


# ── STEP 6: GitHub에 커밋 + PR ───────────────────────────────────────────────


def commit_and_pr(
    issue_num: int,
    issue_title: str,
    code: str,
    tests: str,
    test_output: str,
    plan: dict,
) -> str:
    """코드와 테스트를 새 브랜치에 커밋하고 Draft PR을 연다."""
    repo_info = gh_get(f"/repos/{REPO}")
    default_branch = repo_info["default_branch"]
    sha = gh_get(f"/repos/{REPO}/git/ref/heads/{default_branch}")["object"][
        "sha"
    ]

    branch = f"bot/issue-{issue_num}"
    with contextlib.suppress(Exception):  # 브랜치 이미 존재
        gh_post(
            f"/repos/{REPO}/git/refs",
            {"ref": f"refs/heads/{branch}", "sha": sha},
        )

    header = (
        f"# Auto-generated for issue #{issue_num}: {issue_title}\n"
        f"# Generated: {datetime.utcnow().isoformat()}Z\n"
        f"# Approach: {plan.get('approach', '')}\n\n"
    )

    _push_file(
        branch,
        plan.get("filename", f"solutions/issue_{issue_num}.py"),
        header + code,
        f"fix: solve issue #{issue_num}",
    )
    _push_file(
        branch,
        f"tests/test_issue_{issue_num}.py",
        tests,
        f"test: add tests for issue #{issue_num}",
    )

    pr_body = textwrap.dedent(f"""
        Closes #{issue_num}

        ## 🤖 Auto-generated by Background Agent

        **Approach:** {plan.get("approach", "")}
        **Complexity:** {plan.get("complexity", "unknown")}
        **Tests:** {"✅ Passed" if "1 passed" in test_output or "passed" in test_output else "⚠️ Check logs"}

        <details><summary>Test output</summary>

        ```
        {test_output[:800]}
        ```
        </details>

        <details><summary>Generated code</summary>

        ```python
        {code[:600]}
        ```
        </details>
    """).strip()  # noqa: E501

    r = requests.post(
        f"https://api.github.com/repos/{REPO}/pulls",
        headers=GH,
        json={
            "title": f"[bot] fix #{issue_num}: {issue_title}",
            "head": branch,
            "base": default_branch,
            "body": pr_body,
            "draft": True,
        },
    )
    if r.status_code == 422:
        return "(PR already exists)"
    r.raise_for_status()
    return r.json()["html_url"]


def _push_file(branch: str, filepath: str, content: str, message: str):
    """GitHub Contents API로 파일 1개를 커밋한다."""
    url = f"/repos/{REPO}/contents/{filepath}"
    existing = requests.get(
        f"https://api.github.com{url}", headers=GH, params={"ref": branch}
    )
    sha = existing.json().get("sha") if existing.ok else None
    payload = {
        "message": message,
        "content": base64.b64encode(content.encode()).decode(),
        "branch": branch,
    }
    if sha:
        payload["sha"] = sha
    gh_put(url, payload)


# ── LLM 호출 ─────────────────────────────────────────────────────────────────


def _llm(prompt: str, temperature: float = 0.2) -> str:
    """Upstage Solar 모델에 프롬프트를 보내고 답변 텍스트를 반환한다."""
    r = requests.post(
        "https://api.upstage.ai/v1/chat/completions",  # Upstage Solar endpoint
        headers={"Authorization": f"Bearer {UPSTAGE_API_KEY}"},
        json={
            "model": "solar-pro4",  # 코딩+에이전트 최적화 모델
            "messages": [{"role": "user", "content": prompt}],
            "temperature": temperature,
        },
        timeout=90,
    )
    r.raise_for_status()
    return r.json()["choices"][0]["message"]["content"].strip()


# ── 하네스: AI가 삽질하는 걸 조기에 잡는 저렴한 체크 ────────────────────────


def check_syntax(code: str) -> tuple[bool, str]:
    """pytest를 돌릴 것도 없이 즉시 걸러내는 공짜 체크."""
    try:
        compile(code, "<generated>", "exec")
        return True, ""
    except SyntaxError as e:
        return False, str(e)


def sub_agent_review(
    code: str, tests: str, issue_title: str
) -> tuple[bool, str]:
    """메인 생성 루프와 엇박자로 끼어드는 독립 검토자.

    같은 모델이 방금 쓴 코드를 같은 맥락으로 또 보면 자기 실수를 못 잡으므로,
    완전히 새 프롬프트로 "저자가 아닌 리뷰어" 역할만 맡겨 다시 묻는다.
    """
    prompt = f"""
You are an independent reviewer (not the author). Issue: {issue_title}

CODE:
{code[:2000]}

TESTS:
{tests[:1000]}

Look only for real correctness bugs (ignore style). Reply with exactly one line:
OK
or
PROBLEM: <one sentence>
"""  # noqa: E501
    reply = _llm(prompt, temperature=0.0).strip()
    return reply.upper().startswith("OK"), reply


def progress_note(issue_title: str, attempt: int, status_line: str) -> str:
    """시도마다 짧은 한국어 진행 메모를 만든다 (훅: 매 시도 끝에 호출됨).

    새벽 내내 사람 없이 혼자 도는 걸 아침에 한눈에 보려는 것.
    """
    prompt = f"""
Summarize this coding-agent attempt in ONE short Korean sentence for a human
to read tomorrow morning. Issue: {issue_title}
Attempt {attempt}: {status_line}
Reply with just the one sentence, no preamble.
"""
    try:
        return _llm(prompt, temperature=0.3).strip()
    except Exception:
        return status_line


def post_or_update_comment(num: int, comment_id, body: str):
    """댓글을 새로 남기지 않고 하나를 계속 갱신 — 아침에 볼 진행 기록용."""
    if comment_id is None:
        r = requests.post(
            f"https://api.github.com/repos/{REPO}/issues/{num}/comments",
            headers=GH,
            json={"body": body},
        )
        r.raise_for_status()
        return r.json()["id"]
    requests.patch(
        f"https://api.github.com/repos/{REPO}/issues/comments/{comment_id}",
        headers=GH,
        json={"body": body},
    )
    return comment_id


# ── 이슈 1개 전체 처리 파이프라인 ────────────────────────────────────────────


def _add_label(num: int, label: str):
    """이슈에 레이블 하나를 붙인다."""
    requests.post(
        f"https://api.github.com/repos/{REPO}/issues/{num}/labels",
        headers=GH,
        json={"labels": [label]},
    )


def _verify_code(
    num: int, title: str, code: str, tests: str, limits: dict
) -> tuple[bool, str]:
    """문법 → pytest → 리소스 → 독립 리뷰 순서로 검증한다.

    (통과 여부, 검증 출력)을 반환하고, 앞 단계가 실패하면 뒤는 건너뛴다.
    """
    syntax_ok, syntax_err = check_syntax(code)
    if not syntax_ok:
        log(num, f"HARNESS FAIL — {syntax_err}")
        return False, f"문법 오류(하네스에서 즉시 차단): {syntax_err}"

    try:
        passed, test_output = run_tests_locally(num, code, tests)
    except Exception as e:
        passed, test_output = False, str(e)

    has_resource_check = any(v is not None for v in limits.values())
    if passed and has_resource_check:
        try:
            passed, res_msg = check_resource_usage(num, code, limits)
        except Exception as e:
            passed, res_msg = False, str(e)
        test_output = f"{test_output}\n\n--- resource check ---\n{res_msg}"

    # 종료 직전 훅 — 통과해서 나가려는 바로 그 순간마다
    # 독립 리뷰어를 한 번 더 부름.
    # (자기가 쓴 코드를 같은 맥락으로 다시 보면 실수를 못 잡는다는 게
    #  알려진 실패 패턴이라, pytest만 믿고 바로 내보내지 않음)
    if passed:
        passed, sub_note = sub_agent_review(code, tests, title)
        log(num, f"SUB-AGENT {'OK' if passed else 'FLAG'} — {sub_note}")
        test_output = f"{test_output}\n\n--- sub-agent review ---\n{sub_note}"
    return passed, test_output


def process_issue(issue: dict, repo_context: str):
    """이슈 1개를 계획 → 생성 → 검증 → PR까지 처리한다.

    검증을 통과하지 못하면 PR 없이 None을 반환한다.
    """
    num = issue["number"]
    title = issue["title"]
    body = issue.get("body") or ""

    log(num, f"START — {title}")

    # 처리 중 레이블
    _add_label(num, "bot-processing")

    # 계획 수립
    plan = plan_solution(title, body, repo_context)
    log(num, f"PLAN — {plan.get('approach', '?')} [{plan.get('complexity')}]")

    # 코드 생성 + 테스트(+ 리소스 검증) + 자가 수정 루프
    limits = plan.get("resource_limits") or {}
    has_resource_check = any(v is not None for v in limits.values())
    if has_resource_check:
        log(num, f"RESOURCE LIMITS — {limits}")

    comment_id = None  # 진행 기록용 댓글 1개를 계속 갱신 (아침에 볼 기록)
    progress_log = []

    error = ""
    passed = False
    for attempt in range(MAX_RETRIES + 1):
        code, tests = generate_code_and_tests(
            num, title, body, plan, repo_context, error
        )
        log(
            num,
            (
                f"GENERATED code={len(code)}c tests={len(tests)}c "
                f"(attempt {attempt + 1})"
            ),
        )

        passed, test_output = _verify_code(num, title, code, tests, limits)
        log(num, f"TESTS {'PASS ✅' if passed else 'FAIL ❌'}")

        # 훅: 시도마다 sub 에이전트가 진행 메모를 남기고, 댓글 하나를 계속 갱신
        status_line = (
            ("PASS" if passed else "FAIL") + " — " + test_output[:150]
        ).replace("\n", " ")
        note = progress_note(title, attempt + 1, status_line)
        progress_log.append(f"- 시도 {attempt + 1}: {note}")
        comment_id = post_or_update_comment(
            num, comment_id, "🤖 진행 중...\n\n" + "\n".join(progress_log)
        )

        if passed:
            break
        error = test_output  # 실패 메시지를 다음 시도에 전달

    requests.delete(
        f"https://api.github.com/repos/{REPO}/issues/{num}/labels/bot-processing",
        headers=GH,
    )

    if not passed:
        # 검증 실패 — 깨진 코드를 올리지 않고, 진행 기록 댓글에 결론만 덧붙임
        final_body = (
            "🤖 진행 기록\n\n"
            + "\n".join(progress_log)
            + f"\n\n**결론: {MAX_RETRIES + 1}번 시도했지만 검증 실패 — "
            "커밋/PR 없이 중단. "
            f"사람이 확인해 주세요.**\n\n"
            "<details><summary>마지막 검증 "
            f"출력</summary>\n\n```\n{test_output[:1500]}\n```\n</details>"
        )
        post_or_update_comment(num, comment_id, final_body)
        _add_label(num, "bot-failed")
        log(num, "FAILED — no PR opened")
        return None

    # 검증 통과 — 커밋 + 푸시 + draft PR (merge는 사람이 직접)
    pr_url = commit_and_pr(num, title, code, tests, test_output, plan)
    log(num, f"DRAFT PR OPENED — {pr_url}")

    final_body = (
        "🤖 진행 기록\n\n"
        + "\n".join(progress_log)
        + f"\n\n**결론: ✅ 검증 통과, Draft PR 오픈 — {pr_url}**"
    )
    post_or_update_comment(num, comment_id, final_body)
    _add_label(num, "bot-done")

    log(num, "DONE")
    return pr_url


# ── 메인: 병렬 실행 ──────────────────────────────────────────────────────────


def main():
    """열린 이슈를 모아 병렬로 처리한다."""
    log("AGENT", f"=== Background Agent start (workers={MAX_WORKERS}) ===")

    issues = fetch_issues(limit=MAX_WORKERS)
    if not issues:
        log("AGENT", "no open issues — idle")
        return

    log("AGENT", f"found {len(issues)} issue(s) — processing in parallel")

    # 리포 컨텍스트는 1번만 읽음 (모든 워커가 공유)
    repo_context = read_repo_context()
    log("AGENT", f"repo context: {len(repo_context)} chars")

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {
            pool.submit(process_issue, issue, repo_context): issue["number"]
            for issue in issues
        }
        for future in as_completed(futures):
            num = futures[future]
            try:
                future.result()
            except Exception as e:
                log(num, f"ERROR — {e}")

    log("AGENT", "=== all done ===")


if __name__ == "__main__":
    main()

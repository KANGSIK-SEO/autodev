# 24/7 Coding Agent

GitHub Issues -> Upstage Solar -> 자가 검증(pytest) -> 통과 시에만 커밋/푸시/draft PR.

## 흐름

```
이슈 열림
   ↓
GitHub Actions 트리거 (또는 30분 cron)
   ↓
background_agent.py 실행
   ↓
리포 구조 파악 → 계획 수립 (Solar)
   ↓
코드 + 테스트 생성 (Solar) → pytest 자가 검증
   ↓
실패 시 에러를 넘겨 최대 2회 재시도
   ↓
통과 ─────────────┬───────────── 끝까지 실패
   ↓                              ↓
브랜치/파일 커밋 + 푸시         커밋/PR 없이
   ↓                           이슈 코멘트 + bot-failed 라벨
Draft PR 오픈 + 이슈 코멘트    (사람이 확인)
+ bot-done 라벨
```

사람 개입 없이 자동으로 일어나는 일은 **코드 작성 → 테스트 생성 → 검증 → (통과 시) 커밋/푸시/PR 오픈**까지입니다.
PR은 항상 **draft**로 열리고, **merge는 사람이 직접** 합니다 (리뷰 없는 자동 merge는 위험).
검증에 끝내 실패하면 깨진 코드를 올리지 않고 이슈에 실패 로그만 남깁니다.

## 설정 (1회)

1. **Settings → Secrets and variables → Actions** 에서 추가:
   - `UPSTAGE_API_KEY` : Upstage Solar API 키 (`GITHUB_TOKEN`은 Actions가 자동 제공)
2. **Settings → Actions → General → Workflow permissions**
   - "Read and write permissions" 선택
   - "Allow GitHub Actions to create and approve pull requests" 체크
3. 라벨 생성 (최초 1회, 없으면 자동 생성되지 않음):
   - `bot-processing`, `bot-done`, `bot-failed`

## 실행 조건

| 트리거 | 조건 |
|--------|------|
| 이슈 오픈/재오픈 | 즉시 |
| 스케줄 | 매 30분 |
| 수동 | Actions 탭 → Run workflow |

이슈에 `bot-processing`이나 `bot-done` 라벨이 붙어 있으면 건너뜁니다 (중복 처리 방지).

## 파일 구조

```
autodev/
├── .github/workflows/coding_agent.yml   # 트리거 & 실행
├── agent/background_agent.py            # 핵심 에이전트 (실제로 워크플로가 실행하는 파일)
├── agent/coding_agent.py                # 구버전 단순 프로토타입 (워크플로 미사용, 참고용)
├── solutions/                           # 생성된 코드 (자동 생성)
├── tests/                               # 생성된 테스트 (자동 생성)
└── logs/                                # 실행 로그 (Actions 아티팩트로 업로드)
```

## 한계 & 개선 포인트

- 리포 컨텍스트를 깊이 읽지 않음 (최대 20개 파일 경로 + 상위 5개 파일 앞부분만) — 큰 리포에서는 부정확할 수 있음
- 같은 이슈를 여러 워커가 동시에 집으면 레이스가 날 수 있음 (현재 `AGENT_WORKERS=3` 병렬)
- rate limit: Upstage / GitHub API 둘 다 있음
- `bot-failed`로 끝난 이슈는 사람이 직접 다시 열거나 라벨을 떼어줘야 재시도됨

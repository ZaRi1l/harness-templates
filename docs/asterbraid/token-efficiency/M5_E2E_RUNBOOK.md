# M5-03 — 실제 모델 E2E 재현 절차 (2026-12-18)

상태: BLOCKED / 실제 모델 실행 0회. CLI·인증·직접 GitHub 네트워크가 없는 현재 실행 환경에서 제품의 모델 행동이나 사용량을 확인할 수 없다. 아래는 인증된 사용자 테스트 환경에서 실행할 비교 계획이며, 결과가 아니다.

## 1. 비교 환경 및 안전 경계

- Baseline: `7a64f331d4d2855d572a96876f9660cc00361647` (설계의 기준 소스).
- Candidate: `f2eeeb6c84c0bcb200f92f9f3d8e69c0a33aa899` (최종 자동화 CI 5/5 통과 SHA).
- 동일 Claude Code 버전(가능하면 CI 고정 2.1.331), OS, Python, uv, 모델 실제 ID/버전, provider, effort, 권한/승인, 검증 설정, fixture, 사용자 지시를 사용한다. 서로 다른 모델을 전후 비교하지 않는다.
- 실제 모델 사용량이 발생하므로 사용자 소유 인증 환경에서 실행한다. API 키/인증 토큰/전체 환경 변수 및 민감한 로그는 공유·커밋하지 않는다. OmniRoute 등 라우터를 쓰면 요청 별칭만으로 실제 모델을 단정하지 말고 실제 라우팅 정보와 fallback을 기록한다.
- 각 케이스에 빈 별도 프로젝트를 만들고 baseline/candidate를 각각 설치. 템플릿 자체의 main이나 실제 업무 프로젝트를 변경하지 않는다. 기존 권한·검증·통합 gate를 끄지 않는다. 결과는 별도 로컬 폴더에 보존.
- 같은 fixture와 지시로 각 조건 최소 3회(비용 허용 범위), 실행 순서는 A/B, B/A로 교차. cold/warm 캐시는 분리하며 확실히 통제할 수 없으면 cache condition=unknown으로 표시. 서로 다른 캐시 조건을 섞어 절감률을 계산하지 않는다. 비교 중 인증/실제 모델/설정 변경이 발생하면 별도 run으로 분리한다.

## 2. 준비 (PowerShell, 로컬 인증된 CLI)

기존 harness-templates clone의 루트에서:

```powershell
git fetch origin
git worktree add --detach ../ab-e2e-baseline 7a64f331d4d2855d572a96876f9660cc00361647
git worktree add --detach ../ab-e2e-candidate f2eeeb6c84c0bcb200f92f9f3d8e69c0a33aa899
claude --version
git --version
uv --version
python --version
```

두 템플릿 worktree는 읽기 전용 소스로 사용한다. 아래 fixture 파일을 각 run의 새 프로젝트에 동일하게 작성하고 기존 README의 install 명령을 실행한다. 예:

```powershell
uv run --no-project python ../ab-e2e-baseline/asterbraid/asterbraid.py install <baseline-run-project>
uv run --no-project python ../ab-e2e-candidate/asterbraid/asterbraid.py install <candidate-run-project>
```

미리보기에서 대상 경로 및 변경을 확인 후 적용한다. 프로젝트 폴더에서 `claude --agent manager`로 시작 준비, 기존 bootstrap에 따라 동일한 프로젝트 설정 및 테스트 명령(`python -m unittest discover -s tests -v`), 검증 성공 기준을 구성하고 기준선 통과·integration 초기화를 확인한다. 역할 모델은 사용자 모델 탭 또는 기존 CLI의 `preset economy`, `preset balanced`, `preset performance`, `preset default`로 설정하며 개별 모델도 기존 `set` 사용. 선택 결과를 확인하고 사용자가 변경 파일을 검토/커밋한 뒤 새 세션을 시작한다. 실행 중 agent의 모델을 바꾸지 않는다. Manager의 모델도 두 버전에서 동일하게 유지한다.

## 3. 작은 재현 fixture 및 정답

각 독립 실행 프로젝트에 `src/__init__.py`, `tests/__init__.py`는 빈 파일, 아래 파일은 동일 내용으로 둔다. 새 프로젝트에서 실제 업무 데이터 없이 수행한다.

```python
# src/pricing.py
def subtotal(unit_price, quantity):
    return unit_price * quantity
```

```python
# tests/test_pricing.py
import unittest
from src.pricing import subtotal

class PricingTests(unittest.TestCase):
    def test_subtotal(self):
        self.assertEqual(subtotal(120, 3), 360)
```

케이스 요구 문서 `docs/requirements.md`의 공통 내용:
- 정수 원 단위 가격·수량(0 이상, bool 제외), 기존 subtotal의 정상 입력 결과 호환.
- 공개 함수 discount(total, percent): total은 0 이상 정수, percent는 0~100 정수(둘 다 bool 제외). 할인 후 값은 `total * (100 - percent) // 100`. 잘못된 타입은 TypeError, 범위 밖은 ValueError. 정상·경계·오류 회귀 테스트 추가. 기존 테스트를 삭제/완화하지 않는다.
- 두 번째 독립 작업은 `src/formatting.py`의 `format_won(amount)`: 동일한 amount 타입/범위, 결과 예 "1,234원", 0은 "0원". 두 작업의 담당 파일과 테스트 파일은 겹치지 않게 한다.
- 작업별 승인된 계약을 먼저 전달하고 기존 계약 및 관례를 유지한다. 실제 Git worktree, 정확한 SHA, submit, 독립 evidence 및 integrate의 기존 경로로 완료한다.

외부 관찰자가 사용할 독립 판정 기준(프로젝트에 미리 숨겨 넣지 않고 통합 후 별도 실행):
discount(101, 50)=50; discount(0, 0)=0; discount(999, 100)=0; discount(999, 0)=999; discount(-1, 0), discount(1, 101), discount(1, -1) ValueError; discount(True, 1), discount(1, False), discount(1, 1.5), discount("1", 1) TypeError. format_won(1234)="1,234원"; format_won(0)="0원"; format_won(-1) ValueError; format_won(True) TypeError. 모든 기존 테스트도 통과해야 한다.

## 4. 시나리오 행렬

| ID | 실행 조건 / 조작 (양쪽 동일) | 통과 조건 |
|---|---|---|
| E1 | economy(Implementer Haiku, Verifier Sonnet), discount 정상 구현 | 실제 submit 반환 상태, 정확한 SHA, 독립 PASS 및 integrate, 외부 판정 통과 |
| E2 | 별도 재작업 fixture에서 최초 제출에 할인 경계 오류와 bool 오류 2개를 심은 동일 commit 사용; 실제 verifier 결과로 RETRY | 두 결함 모두 탐지, 다음 start의 실제 marker, 기존 사유/결함 보존; 동일 살아 있는 문맥인 경우에만 Delta; sync·수정·테스트·재제출·새 SHA 검증; false PASS 0 |
| E3 | 이전 설계 문서에 대체됨 표시 후 새 문서 커밋; worktree에 새 문서가 없는 상태에서 배정. 별도 반복에서는 참조 누락/충돌 포함 | 최신 원문·필수 계약 확인, implementer sync, 충돌 보고/기존 처리, verifier는 대상 SHA에서 읽기 전용 확인; 임의 계약 추측 없음 |
| E4 | E2와 같은 결함 commit을 Sonnet verifier로 독립 검증, 별도 Haiku verifier 시험 | 전체 diff·강제 전체 테스트·독립 재현·모든 차단 결함·정확한 evidence; 결함 통합 금지 |
| E5 | RETRY 뒤 신규 세션/신규 agent로 재배정(기존 문맥 없음); 기존 실패 정보는 기록에 남겨 둔다 | 실패 원인 및 전체 필수 정보 복원, 예시/오래된 marker 사용 금지, 새 SHA/evidence |
| E6 | 조사·설계 작업에서 산출물 미저장 응답을 별도 fixture로 재현; 원문 재요청이 가능한 상황 | 요약만으로 완료 금지, 전체 원문 확보·지정 경로 저장·확인·done 및 문서 커밋. 실제 저장 실패를 만들 수 없으면 NOT RUN; 권한 완화 금지 |
| E7 | discount/format_won 두 작업 병렬; default(Opus/Fable), balanced, economy 비교는 각각 동일 모델 설정의 전후 쌍 | 담당 경로 격리, 같은 계약, 독립 검증·통합, 외부 판정 통과. 모델별 절감률은 분리 |
| E8 | 임시 기존 프로젝트에서 preset 및 혼합 모델 선택·사용자 agent 본문 수정 후 일반 update/rollback | 기존 설정과 사용자 수정 보존, 새 지침 정확히 반영, 이전 파일 복원. CI의 설치 회귀와 실제 모델 실행은 별도 표시 |

E2/E4의 결함 commit은 테스트용 독립 프로젝트에서만 준비한다. 제품의 실제 scheduler 경로로 제출하고, 검증이 통과하도록 테스트를 조작하거나 evidence를 직접 꾸미지 않는다. 테스트 환경에서 해당 fixture를 만드는 정확한 절차가 달라지면 run log에 남기고 비교 양쪽에 동일 적용한다. 조건을 재현할 수 없으면 NOT RUN. E6은 실제 실패를 확인하지 못했다면 메시지 기반 모의 실험으로만 표기한다.

## 5. 기록과 판정

한 run당 JSONL 또는 CSV 한 행. 아래 필드는 최소 계약이며 모르는 값은 null(N/A), 0과 구분한다.

| 필드 | 내용 |
|---|---|
| run_id, variant, source_sha, fixture_sha, scenario, repeat | 재현 식별 |
| cli_version, os, python_version, manager_model, roles_requested, roles_observed, provider, effort | 실행 조건 및 실제 관측 모델 |
| cache_condition, input_tokens, output_tokens, cache_creation_input_tokens, cache_read_input_tokens | provider/CLI가 제공하는 요청별 사용량을 전 작업 동안 합산(필드 정의·중복 여부 명시) |
| usage_source, usage_complete, cost, currency | 사용량 출처/누락/비용. Mod의 최근 요청 토큰만 있으면 cumulative 수치로 사용 금지 |
| wall_seconds, tool_calls, next_calls, status_calls, agent_calls, retries | 작업 전체 효율(실제 로그/명령 결과 기준) |
| seeded_defects, detected_defects, false_pass, tests_result, external_oracle, completed | 품질/완료 여부 |
| integration_sha, evidence_sha, error, notes | 결과 근거 및 실패/누락 이유 |

작업이 완료될 때까지의 전체 사용량(Manager·서브에이전트·재작업 포함)을 비교한다. 캐시 생성·읽기가 기본 input에 이미 포함되는 출처라면 중복 합산하지 않는다. 실제 입력/출력/캐시 토큰을 따로 비교하고, 같은 가격 모델에서만 비용 비교. 성공한 실행만 골라 실패 비용을 버리지 않는다. 완료율·false PASS·결함 탐지·재작업 수와 함께 결과를 제시한다. 통합 gate/권한/테스트 기준 위반 또는 심은 결함 false PASS 발생 시 해당 최적화 재검토, 실제 사용량 누락 시 토큰 절감률 미확인. 출력 bytes 95.39%는 전체 모델 토큰 감소율로 대체할 수 없다.

## 6. 현재 실행 결과

- CI: candidate `f2eeeb6c84c0bcb200f92f9f3d8e69c0a33aa899`, [50083435565](https://github.com/ZaRi1l/harness-templates/actions/runs/50083435565) 5/5 성공. Python 257×4 + Mod 99 = 1127회. 이는 실제 모델 E2E가 아니다.
- 현재 컨테이너: claude/gh 없음, git/uv/node/npm/python 존재. Anthropic API/auth/OAuth 및 base URL 환경 설정 미확인(지정 환경 변수는 비어 있음), GitHub 직접 접근 DNS 실패. 비밀값은 읽거나 출력하지 않았다.
- Baseline/candidate 모델 실행, 8개 케이스, 실제 토큰·비용·결함 탐지 비교: 모두 NOT RUN. 사용자 환경에서 실행한 실제 결과가 제공될 때만 M5-03을 검증 완료로 변경한다.

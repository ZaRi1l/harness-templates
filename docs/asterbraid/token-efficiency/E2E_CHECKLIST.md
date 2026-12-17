# 회사 PC 실제 모델 E2E 체크리스트
2026-12-18 | 자동화 CI 통과한 개발 후보의 별도 테스트 프로젝트용

## 0. 현재 상태와 범위
- 기준 소스: `7a64f331d4d2855d572a96876f9660cc00361647`.
- 후보 소스: `f2eeeb6c84c0bcb200f92f9f3d8e69c0a33aa899` (최종 CI [50083435565](https://github.com/ZaRi1l/harness-templates/actions/runs/50083435565) 5/5, 1127회 실행 성공). 이후 개발 기록 문서만 변경.
- 이번 재검토에서 제품 코드 추가 수정 없음. 실제 모델 실행 0회, 실제 토큰/품질 비교 미완료. 검증된 출력 95.39% 감소는 종료 100/활성 2 fixture의 brief 바이트에 한정한다. 전체 세션 토큰 절감률이 아니다.
- 회사의 AI/외부 서비스/코드 반출 정책에 따라 승인된 CLI·모델·라우터만 사용. 실제 업무 코드, 고객 자료, 비밀키, 인증 정보 없이 별도 실험 프로젝트로 시작한다. 기존 업무 프로젝트 및 main 변경 금지. E2E용 사용자 별도 다운로드 스크립트는 제품 설치 대상이 아니다.

## 1. 준비 (PowerShell)
- [ ] git/uv/python/claude 버전 기록: `git --version`, `uv --version`, `python --version`, `claude --version`. CLI 및 인증 상태 확인. 회사 승인 모델만 선택. API key/환경 전체 출력 금지.
- [ ] 기존 harness-templates clone 루트에서 `git fetch origin`. 현재 작업 브랜치를 switch/reset할 필요 없다. 다운로드한 `asterbraid_e2e_reviewed.py` 경로에 맞춰 실행(없는 새 workspace 이름):
```powershell
$script = "$HOME\Downloads\asterbraid_e2e_reviewed.py"
python $script prepare --repo . --workspace ../ab-e2e-E1-r1 --scenario E1
```
- [ ] manifest.json setup_complete=true, baseline/candidate 고정 SHA 및 fixture_sha256 확인. 스크립트는 새 폴더만 생성, detached template worktree 등록 및 새 프로젝트 git init -b main. 모델을 호출하지 않는다. 기존 프로젝트 덮어쓰기 금지. 설치 실패 시 새 workspace 이름 사용, 실패 원인 기록. 실험 결과를 원본 업무 Git에 커밋/푸시하지 않는다.
- [ ] baseline-project 및 candidate-project 각각에서 `claude --agent manager` 시작하여 bootstrap. 사용자 확인 뒤 integration에 초기화하고 기존 기준선 테스트 성공 확인. 두 프로젝트의 테스트 명령·verify 설정·권한·모델·effort·CLI 버전·초기 요구 동일.
- [ ] 우선 economy(Implementer Haiku, Verifier Sonnet 별칭). 회사에서 허용된 모델인지 실제 라우팅까지 확인. Manager는 동일 모델. 설정은 기존 모델 탭 또는 `uv run --no-project --offline python .claude/hooks/model_config.py preset economy` 사용(새 실험 프로젝트에서만). 사용자 검토 뒤 변경된 모델 파일을 명시적으로 커밋, 새 세션 시작. 동일 모델을 허용하지 않거나 라우터 fallback이면 양쪽 조건 재조정/분리. 실제 모델 관측값을 기록.
- [ ] `uv run --no-project --offline python .claude/hooks/sched.py status` 및 `git status --short` 확인. 초기화/기준선이 정상이고 깨끗한 integration인지 확인. 사용량 계측 시작 시점을 동일하게 정한다(bootstrap 별도 집계 추천). 새 세션에서 요구 문서 전달.

## 2. 첫 시험: E1 정상 구현
같은 요청을 양쪽에 전달:
> docs/requirements.md에 명시된 기능을 구현해줘. 요구 분석부터 기존 Asterbraid 작업 등록·독립 구현·테스트·검증·통합 절차를 그대로 사용해. 제품 코드나 테스트를 임의로 약화하지 말고, 권한 및 검증 거부는 우회하지 마. 통합 완료 후 보고해줘.

- [ ] manager: 실제 start marker 사용. candidate의 최초 지시 필드 GOAL/PATHS/FORBID/CRITERIA/REFS/DECISIONS 확인. 관련 계약은 빠짐없이 전달. baseline에 candidate 형식을 강요하지 않는다.
- [ ] implementer: 별도 worktree, 담당 파일만 수정, 정상/경계/오류 테스트, 커밋 후 submit 실제 반환 및 SHA. 실패 상태를 완료로 보고하지 않는다.
- [ ] verifier: 구현자와 독립 배정, 대상 worktree/전체 SHA 일치, 전체 diff, verify.py --force 전체 테스트, 직접 재현, evidence 실제 기록. 구현자 설명을 그대로 PASS하지 않음.
- [ ] integration: 기존 integrate.py로 MERGED/COMPLETED 확인. 사용자가 main 반영할 필요 없음. 담당 밖 변경, 남은 오류/미완료/프로세스 확인.
- [ ] 아래 외부 검증은 통합 완료 후 프로젝트 integration 체크아웃에서 각자 실행(신뢰하는 테스트 프로젝트 코드만 실행):
```powershell
python -m unittest discover -s tests -v
python $script check --project . --scenario E1
```
두 명령 모두 성공, 기존 테스트 보존이 필수. oracle은 기능 결과 검사일 뿐 실제 독립 evidence/통합 검사를 대체하지 않는다.

## 3. 우선순위 후속 검증
- E7: 새 workspace에서 `--scenario E7`, discount와 format_won 병렬. 두 구현자가 서로의 파일을 침범하지 않고 각자 정확한 SHA로 제출. 의존성 없이 병렬, 대기 팀원 슬롯/cleanup 정상. E7 oracle은 `--scenario E7`.
- E2/E4: 별도 결함 실험(상세 [M5_E2E_RUNBOOK.md](M5_E2E_RUNBOOK.md)). 할인 경계/ bool 오류가 포함된 같은 초기 제출을 양쪽에 재현. 실제 verifier가 둘 다 찾고 FAIL evidence → RETRY, 통합 거부. 그 뒤 실제 manager 재배정, 동일 유효 문맥만 Delta, sync/재수정/테스트/submit/새 SHA의 독립 증거. 이전 증거 재사용 금지. 결함을 숨기기 위해 기존 테스트를 삭제·완화하지 않는다. 사전에 수정 방향을 verifier에게 알려 주지 않는다.
- E5: 별도 run에서 재작업 중 실제 신규 세션/agent로 변경. candidate가 기존 marker/Delta만 보내지 않고 필수 지시·결함·계약을 복구하는지 확인.
- E3/E6: 별도 run에서 계약 대체/누락과 산출물 미저장 상황. 최신 원문을 확보할 때까지 추측 금지, verifier는 sync/수정 금지.
- E8: 별도 테스트 프로젝트에서 update/rollback 및 사용자 지정 모델/본문 보호. 기존 업무 프로젝트에서는 실험하지 않는다.
- 현재 보조 스크립트는 E1/E7 준비와 외부 기능 oracle만 지원한다. E2~E6/E8은 runbook대로 별도 준비/관찰. 모의 재현을 실제 모델 E2E 통과로 기록하지 않는다.

## 4. 효율 관찰 및 기록
- [ ] 같은 작업/초기 코드/CLI/Manager 및 역할별 실제 모델/provider/effort/권한/검증 기준/캐시 조건. 각 조건 최소 3회(비용 승인 범위), A/B와 B/A 교차. 새 workspace로 매번 초기화. cold/warm 분리; 모르면 unknown.
- [ ] 시작부터 통합/최종 보고까지 Manager와 모든 agent의 input/output/cache creation/cache read 토큰·비용, tool/next/status/agent 호출, retry 횟수, wall time, 완료율, 결함 탐지 수, false PASS를 기록. 사용량 출처 및 누락 여부 명시. Mod 최근 요청 토큰을 누적값으로 합산하지 않는다. provider에서 input에 cache가 이미 포함되어 있으면 중복 계산 금지. 비용은 같은 모델/요금 조건 비교. 라우터 실제 모델/ fallback 관측이 안 되면 모델별 효율 결론 보류.
- [ ] 초기 E1은 동작 확인(sanity), E7/재작업/긴 작업을 통해 절감 효과 평가. 작업 100개 종료 fixture의 brief 절감은 장기 세션용 지표이며 작은 E1에서 큰 절감을 기대할 근거 없음.
- [ ] 결과 저장 예시: variant, scenario, repeat, source_sha, fixture_sha, model_actual, cache_condition, usage_source, usage_complete, input_tokens, output_tokens, cache_creation_input_tokens, cache_read_input_tokens, cost, duration_s, retries, defects_detected, false_pass, completed, integration_sha, notes. 미확인은 null, 0과 구분. 원본 로그는 회사 승인 범위에서 로컬 보관; 외부 공유 시 민감 정보 제거. 누락/실패 실행도 비용 비교에서 제외하지 말고 실패로 기록.
- [ ] 결과 해석: baseline 대비 토큰/비용이 실제 줄고, 완료율·결함 탐지 및 검증 강도가 떨어지지 않는지. 품질 저하나 비용 증가이면 해당 규약 재검토.

## 5. 즉시 중단/원인 확인 기준
- Hook 오류 반복, Agent 호출 marker 누락, start 거부 후 무단 호출, worktree/권한 위반, 예전 SHA 증거 재사용, 미해결 오류·실패 테스트를 PASS로 처리, verifier 미판정인데 통합, 심은 결함 통합, 기존 업무 프로젝트/보호 브랜치 변경, 승인되지 않은 모델/정보 전송, 비용 한도 초과.
- 동일 오류 반복 시 다음 실행만 계속 시키지 않는다. 오류 원문·실행 명령·작업 ID·SHA·현재 상태를 저장. `sched status`/필요 시 `status --json`, `next` 및 실제 verify.py log_path/Full log 확인. `state.json` 직접 수정·Hook 제거·--force 우회·강제 replace 금지. verifier의 `verify.py --force`는 전체 테스트를 강제하는 정상 옵션이며 Gate 우회가 아니다.
- 일상 요약 brief, 개별 완료/TaskStop/deps/최종 정리에는 상세 status. 새 배정할 일이 없으면 차례 종료, 반복 polling/빈 조회 루프 금지. 자동 진행이 막히면 사유를 구분하고 기존 복구 절차.
- 모델 행동과 사용량 결과를 확보한 뒤 M5-03/04를 갱신하고 실제 업무 적용/main 반영 여부를 판단. 실제 사용량 수치 없이 총 토큰 절감률을 확정하지 않는다.

## 6. 이번 추가 점검
- 최종 브랜치와 기준 변경 범위, 최종 CI 이후 문서 전용 변경 확인. manager/implementer/verifier/절차와 cmd_status 재검토. 제품 변경 추가 없음.
- 다운로드 보조 스크립트 reviewed: 새 프로젝트 Git 초기화·Git root·설치 필수 파일 존재 검사 보강. Python 문법 및 로컬 unittest 3개 통과(E1/E7 동일 fixture/정상 및 오류 oracle/덮어쓰기, repo 경계, 실제 Git detached worktree+모의 설치기 orchestration). 실제 Asterbraid 설치는 직접 GitHub DNS 실패로 이 컨테이너에서 미검증. 실제 모델 호출 0회.
- 사용자의 마지막 전체 테스트 요청에 따라 이 문서 커밋은 [skip ci] 없이 push하여 기존 5-job CI를 다시 실행한다. 추가 실행의 결과는 GitHub Actions에서 확인. 기존 5/5 통과 소스와 제품 파일은 동일하다.

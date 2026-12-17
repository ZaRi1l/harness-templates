# 구현 계획 Rev.4
기준 설계: DESIGN.md, 기준 소스 7a64f331d4d2855d572a96876f9660cc00361647, 브랜치 feat/asterbraid-token-efficiency.
작업 상태는 HANDOFF.md에 기록. 단계마다 소규모 구현→관련 테스트→전체 회귀→검토 및 결함 수정→개발 브랜치 커밋→문서 갱신. 구현 전 실제 HEAD와 파일 내용 재확인. 단계별로 기존 지침 크기 테스트를 만족시킨다. main 병합 금지; 다른 템플릿 수정 금지.

| ID | 작업 | 수정 위치 / 인수 기준 |
|---|---|---|
| M0-01 | 브랜치 및 환경 확인 | 브랜치는 계획 저장 시 생성; HEAD/기준 소스/환경 확인, 기존 변경 보존 |
| M0-02 | 기존 테스트 실행 | python -m unittest discover -s tests -v; 실패는 기준선으로 기록하고 관련 결함 구분; Mod 테스트는 가능 범위 |
| M0-03 | 기준 출력량·지침 측정 | status/brief 빈 상태 및 누적 완료/활성 혼합 fixture, 바이트/행 수; 모델 E2E 기준선 가능 시 먼저 측정 |
| M1-01 | 최초 지시 고정 필드 | agents/manager.md 루프 66~69행 근방, 기존 marker 및 role별 필수 정보, 기존 예산 준수 |
| M1-02 | 역할별 결과 | implementer/verifier/architect/researcher/designer 보고 절; 저장 실패 원문 복구, 검증 근거 유지, 불필요한 조회 방지 |
| M1-03 | retry/복구 | manager/implementer, 동일 유효 문맥만 Delta; 신규/유실 시 전체 지시; sync/submit/marker 유지 |
| M2-01 | 문서 참조 | manager.md 요구 문서/루프, 관련 절·경로·결정·conventions 및 공통 계약 |
| M2-02 | 점진적 탐색 | implementer/verifier/architect/researcher/designer 및 필요 시 공통 규칙, 전체 diff 유지, 지도/관례 색인 유지 |
| M2-03 | 누락 복구 검증 | 대체됨/문서 누락/충돌/sync, 역할별 허용 동작; 신규 RAG 없음 |
| M3-01 | status --brief | hooks/sched.py cmd_status만 분기 수정; tests/test_asterbraid.py TestStatusBrief 추가 |
| M3-02 | 조회·로그 지침 | manager/implementer/verifier 및 필요한 역할; verify.py 출력/정책 유지 |
| M3-03 | 호환성 검증 | status·json·next·state·dashboard 및 SessionStart 동작, 기존 경고 |
| M4-01 | 공통·역할 지침 중복 정리 | asterbraid.md, agents/*.md; 중요 반복 허용, 예산/필수 규칙 유지 |
| M4-02 | 기존 Skill 활용 | 필요한 기존 Skill만 수정, 신규 엔진/의존성 없음 |
| M4-03 | 설치·모델 보존 | 기존 installer/rollback/model preset, 사용자 변경 파일 보호; 필요 시 테스트 추가 |
| M5-01 | 전체 설계/코드 리뷰 | 변경 범위, 계약·권한·독립 검증·강제 테스트 보존 확인 |
| M5-02 | 전체 자동화/CI | Python/OS matrix 및 Mod, 실패 수정 및 재검증 |
| M5-03 | 소형·혼합 모델 E2E | 실제 인증 환경에서 아래 시나리오; 미실행은 분리 기록 |
| M5-04 | 효율 비교 | 같은 작업·모델·설정/캐시 조건의 기준선 대비; 품질 저하 시 롤백 검토 |
| M5-05 | 최종 보고 | 실제 결과·한계·커밋·남은 일 기록, main 변경 없이 종료 |

## 구체적인 코드 수정
- sched.py cmd_status (기준 678~724): 기존 out 계산 및 a.json early return 그대로, brief/non-brief 출력 분기만 수정. 일반 status의 기존 행 포맷과 warning suffix 유지. brief에서는 전체 상태 count와 완료/취소 count, 모든 미완료 task 행, 브랜치/slots/ready_now, 기존 주의사항. 추가 주의사항(승인/미리보기 후속 요청)은 기존 attention 활용 가능성을 검토하되 중복 출력 피하기. 미완료의 이유/상세는 기존 조회 경로 유지. 빈 프로젝트 초기화 정보 유지. 상세/JSON 호환 및 두 플래그 동시 기존 JSON 우선.
- agents 및 asterbraid.md: DESIGN.md의 규칙을 기존 섹션에 최소 삽입/대체. 새로운 의존성·도구 권한·frontmatter 모델 수정 없음. Explore는 필요가 입증될 때만 변경.
- 기존 skills: 원문 복구와 필수 규칙 유지, 불필요한 중복 설명만 정리.
- 변경하지 않을 파일: sched_rules/store/view, verify.py, integrate.py, model_config.py, settings.json, asterbraid.py, Mod, CLAUDE.md 기본 계약(문제 발견 전까지).
- 사용자용 변경 설명: asterbraid/DESIGN.md, README.md. 개발 기록은 루트 docs/asterbraid/token-efficiency/ (설치 파일과 분리).

## 자동화 테스트 계획
기존 TestAgentRules/AgentMarker/ProjectMap/VerifierAssignment/Installer/ModelFileConfig/NextAttention 및 inherited scheduler/integration regression 보존. 프롬프트 정적 검사는 규칙/예산/필드/예시와 기존 동작 보존 검사용이며 실제 LLM 행동 증명이 아님.
TestStatusBrief: 빈 상태, 완료·취소가 많은 상태(100건 fixture 또는 적합한 생성 방법), 모든 미완료 상태 및 RETRY/BLOCKED 사유, pause/away/all, 열린 결정·사용자 의견·미리보기 승인/후속, hook 누락/장기 작업/backlog 경고, 일반 status의 기존 행/JSON 계약, 동시 플래그, 조회 전후 state.json/dashboard.json 및 Git HEAD 불변. lock 같은 일시적 파일 존재 여부를 영속 상태 변경으로 오인하지 않음. tests/test_autonomous.py AutoCase.sched/ok 및 ModsCase 재사용. 테스트 추가는 기존 테스트 완화 없이.
기존 CI: .github/workflows/test.yml, Windows/Ubuntu Python 3.8/3.12 및 Claude Code 2.1.331 Mod validate/test. 실행 환경마다 실제 실행 여부 기록.

## 실제 모델 E2E
동일 fixture/요구로 baseline과 update 비교. (1) Haiku implementer 정상 구현 및 제출 (2) 결함 재작업 Delta (3) 계약 누락·대체·추가 탐색 (4) Sonnet verifier 독립 결함 탐지, 필요한 경우 Haiku verifier 설정도 시험 (5) 문맥 유실 및 신규 agent 전체 지시 (6) 연구/설계 파일 저장 실패 원문 복구 (7) 혼합 병렬·기존 프리셋 Opus/Fable 회귀 (8) 기존 사용자 모델 설정 설치 업데이트 보존. 의도적인 결함을 검사하며 false PASS 방지. 검증/통합 gate를 우회하지 않음. 실제 Claude Code/인증이 없다면 미실행으로 표시하고 가짜 E2E 결과 금지.


## CI 실행 주기 변경 (2026-12-17 사용자 승인; 기존 Rev.4/Rev.5의 CI 주기보다 우선)
- 세부 ID마다 구현·관련 단위 테스트(실행 가능한 환경)·정적/코드 검토·커밋/푸시·HANDOFF 갱신. 중간 커밋은 원칙적으로 [skip ci]. 실행하지 못한 테스트는 PENDING/미검증으로 명시하고 완료를 과장하지 않는다.
- M0~M5 각 마일스톤의 마지막에 전체 회귀 및 기존 GitHub Actions 5개 job 실행, 로그/결과 확인, 결함 수정·재검증 후 마일스톤 완료 처리. 중요 변경, 로컬 실행 불가, 기준선 확보 등 실제 검증에 필요한 경우에만 추가 CI 허용. 기존 workflow/제품 검증 gate는 변경하지 않는다.
- 진행 중인 CI가 concurrency로 취소되지 않게 주의. CI는 대상 커밋의 소스에만 유효하며, 이후 제품 코드 변경을 검증한 것으로 간주하지 않는다. 문서 전용 후속 커밋은 [skip ci] 가능. main 수정/병합 금지.

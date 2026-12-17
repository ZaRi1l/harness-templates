# Asterbraid Token Efficiency — 설계 Rev.4
작성: 2026-12-17 (설계 및 구현 계획 최종 정적 검토)
대상: ZaRi1l/harness-templates 의 asterbraid/ (Pure Harness 및 독립 asterbraid 저장소가 아님)
기준 소스 커밋: 7a64f331d4d2855d572a96876f9660cc00361647
개발 브랜치: feat/asterbraid-token-efficiency
상태: 설계 확정, 구현 전. 자동화 테스트와 실제 모델 E2E 및 토큰 절감은 아직 미검증.

## 목표와 범위
동일 모델·동일 요구사항에서 불필요한 컨텍스트, 중복 메시지, 출력, 지침 소비를 줄인다. 특히 Haiku/Sonnet 혼합 설정에서도 기존 안전장치 및 검증 강도를 유지한다. 단순히 문장 길이나 토큰 수를 줄이는 대신 완료 품질과 재작업까지 고려한다.
신규 DB, 통신 엔진, JSON/YAML 파서, RAG/임베딩, 별도 사용량 대시보드, 자체 compact, 범용 명령 래퍼, 자동 모델 하향, 스케줄러 전면 재설계는 제외. Claude Code 기본 기능과 기존 Mod를 활용한다.
다른 템플릿, main, 모델 설정, settings.json, state/dashboard schema, marker, 권한, 상태 전이, 검증 증거, worktree 격리 및 integrate gate는 변경하지 않는다. 예외는 근거 있는 결함과 별도 검토가 필요한 경우에만.

## 현행 코드 근거 (기준 커밋)
- .claude/agents/manager.md: 루프 48~73행, marker 및 Agent/SendMessage, 역할별 필수 지시, 재작업, TaskStop, 반복 조회 금지. 사용자 결정 절의 status --json 유지.
- .claude/agents/implementer.md: 24~38행 관련 계약, sync, 정상/오류/회귀 테스트, submit, SubagentStop, 보고.
- .claude/agents/verifier.md: 독립 판정, 정확한 SHA, 전체 diff 및 강제 전체 테스트, 직접 재현 1~3개, 모든 차단 결함, evidence/design-review. 줄이지 않는다.
- .claude/hooks/sched.py: cmd_next 136~155, cmd_start 158~227, cmd_submit 502~532, cmd_evidence 534~554, cmd_sync 658~676, cmd_status 678~724, recover 760~. 상태가 권위 원천이며 메시지는 설명이다.
- .claude/hooks/sched_rules.py: brief 409~411, attention 419~437, project_map 440~443, marker 446~448. 기존 규격 유지.
- .claude/hooks/verify.py: tail 438~445, 전체 로그 저장 및 결과 보고 568~617. 기존 요약·검증 및 캐시 정책 그대로.
- .claude/hooks/integrate.py: 정확한 제출 SHA, 기준에 맞는 독립 증거, full test 보고서, 병합 트리 전체 테스트 유지.
- .claude/settings.json: SessionStart의 status --brief, Stop/SubagentStop 검증 훅 유지.
- .claude/skills/asterbraid-dashboard/hooks/core.ts: marker 파싱 (134~145); register.tsx 및 README의 기존 사용량 관측은 누적 전체 토큰과 동일하지 않음.
- asterbraid.py: 기존 설치 해시 및 model-only update 보존; tests/test_asterbraid.py의 TestAgentRules, TestAgentMarker, TestProjectMap, TestVerifierAssignment, TestInstaller, TestModelFileConfig 활용.
- DESIGN.md의 기존 e2e5 교훈: 반복 next 491회, 캐시 읽기 과소비. 이미 차례 종료 지침이 있으므로 새 polling/감시 에이전트 금지.

## M1 통신 및 재작업
공통 marker 첫 줄은 start(설계 검토는 next)에서 받은 원문 그대로. 자연어 기반 고정 필드(프롬프트 규약이며 기계 파싱 또는 실패 gate 없음). 작은 모델도 이해하기 쉽도록 간단한 예시와 명시적 필수 정보 사용.
최초 구현 지시 예:
    [auto-task id=T001 pool=implement attempt=1]
    GOAL: ...
    PATHS: ...
    FORBID: ...
    CRITERIA: ...
    REFS: ...
    DECISIONS: ...
실제 해당 시 MAP, conventions, deps, 승인 미리보기 버전·해시 포함. 정보 없음과 미확인을 구분. Verifier 지시에는 작업 ID, worktree, 전체 head SHA, 완료 기준, 배정된 이름, 검증 관점, 통합 기준과 관련 계약 포함; 판정이나 evidence 명령을 미리 작성하지 않는다. 설계 검토는 pool=review, 설계·요구 문서 기준(일반 검증과 구분).
역할별 결과:
- Implementer: 실제 submit 성공/거부/막힘, SHA, 실행 명령과 결과 줄, 특이사항·남은 문제·프로세스. worktree/branch/변경 파일 등 기존 정보는 필요한 경우 유지하고 이미 Manager가 가진 것만 중복 제거. SUBMITTED는 보고 라벨이지 state.json의 상태가 아님.
- Verifier: 실제 판정·SHA·범위·명령/결과·직접 재현·모든 차단 결함(파일:줄, 이유, 재현, 기대 결과) 및 비차단 메모, evidence 기록 결과. 증거 누락 금지; 보고로 evidence 대체 금지.
- Architect/Researcher: 지정 output 파일 저장 확인 시 경로·핵심 결론·불확실성·작업 분할/의존·사용자 결정만 보고; 저장 실패 시 전체 결과와 사유를 보고하여 기존 Manager 원문 복구 절차 유지. Designer: 버전·해시·결정사항·대안/추천·스킬.
- Explore: 위치·근거·미확인만(현행 유지 우선).
재작업: manager가 먼저 sched start로 재배정. 동일 살아 있는 agent이며 문맥과 계약의 유효성을 확인할 수 있을 때에만 새 marker + 결함 전부 + 변경된 조건 + sync→fix→test→submit. 신규/compact/재시작/문맥 불확실/계약 변경 시 전체 필수 지시로 복원. 누락되면 추측하지 않고 Manager에 요청. 추가 조회가 필요한 정보까지 제거하지 않는다. 모델의 보고 형식 오류만으로 정상 submit/evidence를 거부하지 않는다.

## M2 컨텍스트
기존 cmd_next의 map/conventions/dispatch/notes 및 기존 문서 색인 활용. Manager는 확인된 관련 요구·설계 절, 경로, 계약, 사용자 결정, 코드 위치를 전달. 공통 규칙과 모든 적용 계약·완료 기준은 필수; 관련 범위부터 읽되 추가 탐색 허용. Verifier 전체 diff 및 독립 탐색 유지. MAP 60줄/CONVENTIONS 40줄 기존 규칙과 [사용자 지정] 우선 유지. stale/대체됨/누락 시 최신 원문·실제 코드 확인, implementer는 worktree에서 sched sync; sync 충돌 기존 처리 유지. 모순·불확실한 계약은 보고. 임의 토큰/읽기 제한 없음. Scheduler 추가 context 명령 및 schema 변경 불필요.

## M3 출력
cmd_status의 if not a.brief or tasks 분기 개선. --brief일 때 브랜치, 슬롯, 모든 상태 집계, 미완료 작업 개별 표시(READY/PENDING/RETRY/BLOCKED/VERIFYING/MERGING/AWAITING_APPROVAL 등, 상태를 하드코딩하지 말고 COMPLETED/CANCELLED만 제외), ready_now, 기존 pause/away/decision policy/사용자 의견/경고 및 backlog 경고 유지. 기존 RETRY/BLOCKED 사유 표시 보존. 필요한 승인/후속 요청은 기존 next attention에서 확인할 수 있도록 유지하며 간략 출력에서 식별 가능하게 한다. 완료·취소 작업은 수치로 제공, 상세 상태 조회로 복원. 미완료 수가 많아도 숨기거나 임의 상한을 두지 않는다. status 및 status --json의 기존 출력 그대로 (둘 다 지정 시 기존 json 우선). 조회는 read-only, state/snapshot/git 변경 없음. 설정·SessionStart 변경 없음. Manager의 시작·일상 요약에 brief를 사용할 수 있으나 TaskStop/deps/결정 확인에는 기존 상세·JSON 사용. next/submit/evidence 출력 변경 없음.
verify.py는 기존 tail 및 전체 로그 보존 활용, 재실행 정책 변경 없음. 구현/조사는 stat·관련 범위·오류 주변 우선, 검증 전체 diff와 전체 테스트 유지. 로그는 임의로 성공 판정하지 말고 원문 필요 시 확인; 기존 저장 수명은 변경하지 않는다.

## M4 지침
공통/역할 지침의 부가 설명 중복만 제거, 중요 규칙의 의도적 반복은 허용. 기존 asterbraid-procedures, bootstrap, architecture-design, preview-workflow 활용. 핵심 권한/역할/검증 규칙은 상시 명시, 모델이 여러 Skill을 읽어야 기본 작업이 가능한 설계 금지. 모든 M1~M4 단계에서 기존 TestAgentRules 문구와 예산(Manager 109줄/11971 CRLF 기준, 공통 61줄/6474) 준수. 새 Skill은 원칙적으로 추가하지 않는다. 모델 frontmatter와 사용자 지정 보존.

## 검증/성공 기준
기존 테스트, Python 3.8/3.12 × Windows/Linux CI 및 Mod 검증. 정확한 SHA·criteria·검증 수·독립 판정·전체 테스트·권한·사용자 결정·모델 설정·설치/업데이트/롤백 회귀 유지.
실제 E2E는 Haiku/Sonnet 우선, 기존 Opus/Fable 및 혼합 프리셋 포함. 테스트 통과만으로 모델 행동을 인증하지 않는다. 동일 모델/버전·작업·기준 커밋·설정·검증 기준에서 전후 여러 회차, 캐시 조건 명시. 입력/출력/캐시 생성/읽기(가능한 범위), 재작업 수, 완료율, 심은 결함 탐지, 시간, 실제 사용량 비교. 지표 미제공은 미확인으로 기록; 바이트/출력 행 수는 대리지표이지 토큰 실측 아님. 절감률 약속 없음. 품질 감소 또는 추가 조회 증가 시 해당 최적화 재검토/되돌림.

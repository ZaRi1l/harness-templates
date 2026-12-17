# Asterbraid Token Efficiency — 세션 인수인계
갱신: 2026-12-17
저장소: ZaRi1l/harness-templates
개발 브랜치: feat/asterbraid-token-efficiency
기준 main SHA: 7a64f331d4d2855d572a96876f9660cc00361647
대상: asterbraid/와 관련 tests/ 및 문서. pure_harness_engineering 저장소 또는 다른 템플릿과 혼동하지 말 것.

## 읽을 순서
1. 이 문서
2. 같은 폴더 DESIGN.md (Rev.4)
3. 같은 폴더 IMPLEMENTATION_PLAN.md (Rev.4)
4. 같은 폴더 FINAL_CODE_REVIEW.md (Rev.5 상세 보완; 충돌 시 우선)
5. 실제 브랜치 HEAD 및 대상 파일/테스트 확인

## 현재 상태
설계, 소스 정적 분석, 계획 재검토 완료. Rev.5 상세 코드 검토 문서 추가. 별도 개발 브랜치 생성 및 계획 문서 저장 단계. 제품 코드 수정 0건, 테스트 실행 0건, 실제 모델 E2E/토큰 절감률 미측정. M0-01은 브랜치 생성 부분만 완료; 개발 환경/HEAD 확인 남음. M0-02부터 기준선 테스트 시작해야 함. 기존 main은 수정하지 않음.
M0~M5의 나머지 모든 작업 미착수. 문서 저장 커밋 SHA는 이 문서가 아니라 Git 기록에서 확인한다.

## 진행 규칙
- 사용자는 작은 작업 단위로 진행, 구현→단위/통합/회귀 테스트→검토/결함 수정→개발 브랜치 커밋·푸시→문서 상태 갱신을 선호한다. 실행하지 않은 테스트는 통과로 쓰지 말 것.
- main 직접 수정/병합 금지; 작업 브랜치 외 변경 금지. 기존 템플릿 보안 규칙 및 검증 gate 유지. 개발 브랜치의 문서 저장은 사용자 요청에 따른 것.
- 큰 새 시스템 개발 금지. 소형 모델(Haiku/Sonnet)의 안정성을 필수 기준으로 삼되 실제 E2E 전에는 정상 작동을 단정하지 말 것.
- 제품 코드 외 기존 사용자 설정 및 로컬 프로젝트는 건드리지 않음.
- Claude Code 실제 모델 E2E에는 실행 환경 및 인증이 필요. 환경 부족 시 정적/자동화 검증과 실제 모델 검증을 구분하여 남길 것.
- 이 문서를 각 작업 종료 시 갱신: 완료 ID, 실제 커밋, 실행 명령/결과, 실패·미검증·다음 ID. 기존 기록 삭제하지 않고 필요한 경우 정정.
- 다음 세션에는 "harness-templates의 feat/asterbraid-token-efficiency에서 docs/asterbraid/token-efficiency/HANDOFF.md를 읽고 이어서 진행해"로 재개 가능.

## 다음 작업
M0-01의 개발 환경 및 HEAD 확인 → M0-02 기준선 전체 테스트 → M0-03 기준 출력/지침량 기록. 실제 실행 환경 확인 전 코드 구현 착수 및 테스트 완료 표시 금지.


## 2026-12-17 — M0-01 환경 및 기준 HEAD 확인 (최신 상태)
이 절이 위 최초 인수인계의 현재 상태/다음 작업을 갱신한다. 제품 코드 변경 없이 M0-01의 원격 기준선 환경 확인을 완료했다. 기준 main `7a64f331d4d2855d572a96876f9660cc00361647`, 검증 대상 개발 HEAD `4751f5f095ce1770e43d5116f2be0d51d81428a6` (ahead 2, behind 0, 차이는 이 폴더의 설계 문서 4개뿐). main 및 다른 브랜치 수정 없음.
- HANDOFF, DESIGN Rev.4, IMPLEMENTATION_PLAN Rev.4, FINAL_CODE_REVIEW Rev.5 전체 읽음. Rev.5 우선.
- 로컬 환경: Git 2.47.3, Python 3.13.5, Node 22.16.0, npm 10.9.2. `git ls-remote https://github.com/ZaRi1l/harness-templates.git refs/heads/feat/asterbraid-token-efficiency refs/heads/main` 실패(128, Could not resolve host: github.com). 로컬 checkout/테스트 불가, claude/gh 실행 파일 없음. GitHub 연결로 읽기/브랜치 쓰기 및 원격 CI 검증 가능. 로컬 실행 및 실제 모델 E2E/인증은 미검증.
- GitHub Actions 기존 push run [50034846458](https://github.com/ZaRi1l/harness-templates/actions/runs/50034846458), 위 정확한 HEAD에서 checkout 및 환경 설정 완료. 기존 `.github/workflows/test.yml` 유지. 이 문서 전용 갱신은 진행 중인 기준선 CI가 concurrency로 취소되지 않도록 커밋 메시지에 [skip ci]를 사용한다. 별도 제품 코드/테스트 변경 없음. 문서 커밋 자체 SHA는 Git 기록에서 확인.

### M0-02 기준선 테스트 (진행 중, 전체 통과 아님)
| Job | 조회 시 상태 | Job ID |
|---|---|---|
| hooks (ubuntu-22.04, 3.8) | success | 154241733557 |
| mod | success | 154241734211 |
| hooks (windows-latest, 3.12) | 실행 중 | 154241734273 |
| hooks (windows-latest, 3.8) | 실행 중 | 154241734283 |
| hooks (ubuntu-22.04, 3.12) | success | 154241734462 |

실행 명령: `python -m unittest discover -s tests -v` (Python 3.8/3.12 × Ubuntu/Windows), `claude plugin validate "$MOD"`, `claude plugin test "$MOD"` (Claude Code 2.1.331). 확인한 로그: Ubuntu 3.12 236 tests, 258.535s, OK; Mod 99 pass, 0 fail, validate 성공. 나머지 job은 최종 conclusion과 실제 로그를 재조회하기 전까지 통과 처리 금지. 이전 run 두 개는 취소됨, 기준선 근거로 사용하지 않음.

### M0-03 지침량 사전 측정 (부분 기록, 정식 완료 아님)
검증 대상 HEAD의 Git blob UTF-8 바이트/행 수(마지막 LF를 별도 빈 행으로 세지 않음). CRLF 바이트는 LF를 CRLF로 변환한 계산값. Git tree의 blob 크기와 일치.
| 파일 | UTF-8 bytes | 행 | CRLF bytes |
|---|---:|---:|---:|
| asterbraid.md | 6409 | 61 | 6470 |
| manager.md | 11844 | 101 | 11945 |
| implementer.md | 3649 | 38 | 3687 |
| verifier.md | 5883 | 53 | 5936 |
| architect.md | 3247 | 31 | 3278 |
| researcher.md | 3335 | 33 | 3368 |
| designer.md | 1795 | 24 | 1819 |
| asterbraid-explore.md | 414 | 9 | 423 |
| 합계 | 36576 | 350 | 36926 |

Manager/공통 지침의 기존 CRLF 예산 충족. 토큰 실측 아님. `cmd_status`의 기존 `if not a.brief or tasks` 및 전체 task 행 출력 분기 확인. 실제 빈 상태/누적 종료·활성 혼합 fixture의 CLI 출력 바이트/행 측정은 아직 하지 않음. 기존 ModsCase/AutoCase.sched 및 RepoTestCase 활용 예정.

### 다음 작업
M0-02의 위 run 최종 결과 및 로그 확인 → 기준선 실패가 있으면 원인 기록/분리 → M0-03 실제 CLI fixture 및 모델 E2E 가능 여부 확인 → M1-01. M0 전체 기준선 확인 전 제품 코드 구현 금지. 실제 인증 환경이 없어 E2E 미실행인 경우 명시. 본 세션에서 추가 제품 변경 0건.

## 2026-12-17 — CI 주기 변경 및 M0-03 측정 준비 (최신)

## CI 실행 주기 변경 (2026-12-17 사용자 승인; 기존 Rev.4/Rev.5의 CI 주기보다 우선)
- 세부 ID마다 구현·관련 단위 테스트(실행 가능한 환경)·정적/코드 검토·커밋/푸시·HANDOFF 갱신. 중간 커밋은 원칙적으로 [skip ci]. 실행하지 못한 테스트는 PENDING/미검증으로 명시하고 완료를 과장하지 않는다.
- M0~M5 각 마일스톤의 마지막에 전체 회귀 및 기존 GitHub Actions 5개 job 실행, 로그/결과 확인, 결함 수정·재검증 후 마일스톤 완료 처리. 중요 변경, 로컬 실행 불가, 기준선 확보 등 실제 검증에 필요한 경우에만 추가 CI 허용. 기존 workflow/제품 검증 gate는 변경하지 않는다.
- 진행 중인 CI가 concurrency로 취소되지 않게 주의. CI는 대상 커밋의 소스에만 유효하며, 이후 제품 코드 변경을 검증한 것으로 간주하지 않는다. 문서 전용 후속 커밋은 [skip ci] 가능. main 수정/병합 금지.

### M0-02 재확인
기준선 run 50034846458, 검증 HEAD `4751f5f095ce1770e43d5116f2be0d51d81428a6`.
| Job | 상태 | ID |
|---|---|---|
| hooks (ubuntu-22.04, 3.8) | success | 154241733557 |
| mod | success | 154241734211 |
| hooks (windows-latest, 3.12) | 실행 중 | 154241734273 |
| hooks (windows-latest, 3.8) | 실행 중 | 154241734283 |
| hooks (ubuntu-22.04, 3.12) | success | 154241734462 |

Ubuntu 3.8 로그 236 tests in 280.918s, OK; Ubuntu 3.12 236 tests in 258.535s, OK; Mod validate 성공 및 99 pass/0 fail. Windows 두 job이 완료될 때까지 M0-02 완료 아님. 기존 run의 취소를 방지하기 위해 이 준비 커밋은 [skip ci].

### M0-03 측정 harness
- `tests/test_asterbraid_token_efficiency.py` 추가. 기존 ModsCase 임시 Git 저장소에서 실제 sched.py CLI를 호출하여 빈 초기 상태, 종료 100건(완료 80/취소 20)+활성 2건(IMPLEMENTING 1/READY 1)을 비교한다. 과거 종료 작업은 테스트 전용 합성 fixture이고 활성 작업은 실제 load/add/start 경로를 사용한다. 제품 상태/검증 gate에 영향 없음.
- status와 status --brief의 stdout 원본 바이트, LF 정규화 UTF-8 바이트, 행 수를 `TOKEN_EFFICIENCY_STATUS` JSON 로그로 기록. JSON 상태 집계, 활성 ID 표시, 조회 전후 state/dashboard 바이트 및 integration HEAD 불변 확인. M3/M5 동일 fixture 재사용. 전체 테스트 discover에 자동 포함.
- 로컬 Python 3.13.5에서 신규 파일 `python -m py_compile` 성공(문법만). 원격 소스 checkout은 DNS 오류(128), archive 다운로드도 불가. 실제 CLI 시험 및 전체 회귀 미실행, 아직 측정값 없음. 기존 CI/제품 코드 수정 없음.
- 다음 작업: 기존 Windows CI 완료 확인 → 측정 harness 포함 HEAD에서 M0 마감 CI 1회 실행(기준선 측정 필요에 따른 예외), 로그의 두 fixture 값과 전체 테스트 결과 기록 → M0 마감 → M1-01. 실제 모델 E2E는 인증 환경 부재로 미검증. 이전 지침량 수치는 유지.


## 2026-12-17 — M0-02 완료 / M0 마감 CI 요청 (최신)
- 기존 기준선 HEAD `4751f5f095ce1770e43d5116f2be0d51d81428a6`의 [run 50034846458](https://github.com/ZaRi1l/harness-templates/actions/runs/50034846458) 5개 job 모두 completed/success. 실제 로그 확인.
| 환경 | 결과 | 실행 시간(테스트) |
|---|---|---:|
| Ubuntu 22.04 / Python 3.8 | 236 tests OK | 280.918s |
| Ubuntu 22.04 / Python 3.12 | 236 tests OK | 258.535s |
| Windows / Python 3.8 | 236 tests, job success | 883.079s |
| Windows / Python 3.12 | 236 tests, job success | 1074.612s |
| Claude Code 2.1.331 Mod | validate success, 99 pass / 0 fail | 7.21s |

- M0-02 완료. 944 Python 테스트 실행 + 99 Mod 테스트 실행 = 1043건 통과(환경별 중복 실행 포함). 기준선 실패 없음.
- M0-03: 측정 harness 포함 커밋 `4289c470cc9abddafbdb896be6162a0c83347cee`에서 제품 코드 변경 없음. 이 문서 전용 후속 커밋은 [skip ci]를 사용하지 않고 기존 push workflow를 실행하여 M0 최종 기준선을 확보한다. workflow 설정은 변경하지 않는다.
- 이 커밋의 정확한 SHA 및 run ID는 Git 기록/Actions에서 확인한다. 현재 M0-03 실행 결과 미확인, 마일스톤 완료 처리 금지.
- 다음: 새 run의 5개 job 최종 상태와 `TOKEN_EFFICIENCY_STATUS` 로그 2개 fixture × 4 환경 확인, 측정값 기록, 결함 발생 시 수정 및 재검증. 이후 M1-01. 실제 모델 E2E는 인증 환경 부재로 미검증. main 수정 없음.


## 2026-12-17 — M0 마감 완료
검증 HEAD `30277a761da2283cc9628e8190fbe9d1b990a2da`, [run 50047066288](https://github.com/ZaRi1l/harness-templates/actions/runs/50047066288). 5개 job 모두 completed/success, 실제 로그 확인.
| 환경 | 결과 | 테스트 시간 |
|---|---|---:|
| Ubuntu 22.04 / Python 3.8 | 237 tests OK | 280.886s |
| Ubuntu 22.04 / Python 3.12 | 237 tests OK | 228.349s |
| Windows / Python 3.8 | 237 tests OK | 970.856s |
| Windows / Python 3.12 | 237 tests OK | 975.198s |
| Claude Code Mod | 99 pass, 0 fail, job success | 5.33s |

총 1047회 테스트 통과(환경 중복 포함). 신규 출력량 테스트에서 상태 집계 및 활성 ID, state/dashboard/HEAD 불변 검사 통과.
| Fixture | Mode | LF bytes (4환경 동일) | Lines | Linux raw bytes | Windows raw bytes |
|---|---|---:|---:|---:|---:|
| empty_initialized | status | 138 | 2 | 138 | 140 |
| empty_initialized | brief | 0 | 0 | 0 | 0 |
| 100_terminal_2_active | status | 8002 | 104 | 8002 | 8106 |
| 100_terminal_2_active | brief | 8002 | 104 | 8002 | 8106 |

M0-01/02/03 완료(자동화 및 바이트/행 기준선). 실제 모델 E2E·토큰 실측 기준선은 인증/실행 환경 부재로 미검증이며 M5에서 별도 확인 필요. 위 지침량 기준값 유지. 제품 코드는 기준 main과 동일. 다음 M1-01, 중간 커밋 [skip ci], M1 마감 시 전체 CI. 기존 규칙/예산 보존. main 수정 없음.


## 2026-12-17 — M1-01 최초 지시 규약 구현
- 대상: `asterbraid/.claude/agents/manager.md`, `tests/test_asterbraid.py`의 TestAgentRules에 정적 계약 검사 추가. 최초 지시의 marker 원문, start 거부 시 호출 금지, next 참조/설계 깊이와 최신 배정 결합, GOAL/PATHS/FORBID/CRITERIA/REFS/DECISIONS, 결정 응답·승인 버전/해시, 검증과 설계 검토 구분 명시. 기존 역할별 지시 표, 재작업 규약(M1-03 대상), 권한·모델 frontmatter 및 scheduler/Mod/설정 불변.
- 기존 설명의 의미를 유지하며 일부 표현을 압축. Manager 11844→11758 UTF-8 B, 101→101행, CRLF 11945→11859 B (상한 11971 B/109행). 기존 TestAgentRules의 Manager 필수 문구 및 신규 계약 문구, frontmatter 동일성, 크기 조건을 JS 정적 대조하여 통과. Python unittest 실제 실행은 아님.
- M1-01 구현/정적 검토 완료, 실제 관련/전체 자동화 테스트는 PENDING(로컬 환경 제한, M1 마감 CI에서 검증). 실제 LLM 지시 수행·토큰 절감 미검증. 중간 커밋 [skip ci], main 변경 없음. 다음 M1-02 역할별 보고 최적화, 이후 M1-03 및 M1 통합/CI. 커밋 SHA는 Git 기록 확인.


## 2026-12-17 — M1-02 역할별 결과 보고 구현
- Implementer: 실제 submit 반환 state/거부/BLOCKED, 전체 제출 SHA, 테스트 명령/결과, 남은 문제·프로세스, manager가 아직 모르는 작업 정보. 제출 거부/Hook 뒤 HEAD 변경은 완료 아님.
- Verifier: 독립 판정, 전체 SHA(설계 검토는 문서 경로), 범위, 명령/직접 재현, 모든 차단 결함의 파일:줄·원인·기대/실제·재현을 evidence notes와 보고에 유지. evidence/design-review 실제 기록 여부 및 거부 사유 보고, 강제 기록/보고로 증거 대체 금지.
- Architect/Researcher: 산출물 저장 확인 후 경로·결론·불확실성·분할/의존·결정만 보고. 실패 시 전체 원문과 사유. Manager 및 기존 procedures: 파일 존재/필수 내용 확인, 요약만 오면 원문 재요청, 원문 복구 후 일반 done과 조사·설계 전용 close를 구분. 기존 절차의 조건 누락을 보완. Designer/Explore는 기존 간결 보고 유지(무변경).
- 코드 근거: cmd_submit은 brief(t) 및 실제 VERIFYING/READY_TO_MERGE, cmd_evidence는 id/state/valid_pass/required(거부 가능), cmd_done 일반 경로는 파일 존재를 검사하지 않음. 제품 scheduler·verify·integrate·Mod·모델 및 권한 frontmatter 불변.
- TestAgentRules 정적 결과/복구 계약 검사 추가. JS로 새 문구 및 기존 일부 필수 문구, frontmatter 동일성, 지침 크기 검사 통과. Manager 11921 B/101행 (CRLF 상한 11971/109), 공통 6470 B/61행(상한 6474/61). Python unittest 실제 실행은 아님; M1 마감 CI에서 전체 검증 PENDING. 실제 LLM E2E/토큰 절감 미검증. 중간 커밋 [skip ci]. 다음 M1-03. main 수정 없음.


## 2026-12-17 — M1-03 재작업·문맥 복구 구현 / M1 마감 CI
- Manager: start 전 사유·모든 차단 결함 확보, 동일 살아 있는 agent 및 유효 문맥/계약 확인 시에만 Delta, 그 외 전체 지시. 신규 marker와 sync 유지. Implementer: 불완전 지시 추측 금지, 새 배정 확인 및 최신 계약/sync/fix/test/submit. 기존 procedures에 상세 복구 절(필요할 때만 조회, 해당 SHA evidence/history, 계약 변경 기존 절차와 증거 재사용 금지) 추가.
- cmd_start가 reason을 초기화하는 실제 코드, attention/criteria_version, 다중 verifier 거부 경로를 재확인. 회귀 테스트 두 개 추가: 정적 문맥 복구 규약, 실제 CLI에서 RETRY reason 초기화 후 evidence/history 복구와 두 번째 verifier/중복 배정 거부 검증. Python 테스트는 아직 미실행.
- M1 전체 정적 대조: 기존 M1-01/02 계약 문구와 Manager 필수 문구 보존, 변경 파일의 frontmatter 동일, Manager 11817 B/101행(상한 11971/109), 공통 6470 B/61행(상한 6474/61). scheduler/상태/marker/검증 및 통합 gate/모델·권한/Mod/다른 템플릿 변경 없음. 세부 복구 규칙을 기존 Skill에 둔 것은 예산 준수 목적.
- M1-01~03 구현 완료, M1 전체 자동화 검증 PENDING. 이 커밋은 [skip ci] 없이 push하여 마감 CI를 실행한다. 실제 LLM E2E/토큰 절감 미검증. 다음: 이 HEAD의 CI 5개 job 및 로그 확인, 결함 수정/재검증, M1 마감 기록 후 M2-01. main 수정 금지.


## 2026-12-17 — M1 마감 완료
검증 HEAD `ad8a7271b8125bcabd0ee804ea72ba3b8e688561`, [run 50055933441](https://github.com/ZaRi1l/harness-templates/actions/runs/50055933441). 5개 job completed/success, 실제 로그 확인.
| 환경 | 결과 | 테스트 시간 |
|---|---|---:|
| Ubuntu 22.04 / Python 3.8 | 241 tests OK | 287.316s |
| Ubuntu 22.04 / Python 3.12 | 241 tests OK | 268.774s |
| Windows / Python 3.8 | 241 tests OK | 1009.258s |
| Windows / Python 3.12 | 241 tests OK | 912.426s |
| Claude Code Mod | 99 pass, 0 fail | 5.08s |

총 1063회 테스트 통과(환경 중복 포함). M1 신규 정적 규약 3개 및 실제 retry/evidence 복구 CLI 회귀 1개, 기존 전체 회귀 통과. 출력량 fixture는 M0와 동일(혼합 status/brief 8002 LF B, 104행, 빈 brief 0 B). M1-01~03 자동화 검증 완료. 실제 모델 E2E/토큰 실측은 여전히 미검증. 다음 M2-01. 문서 전용 [skip ci], main 수정 없음.


## 2026-12-17 — M2-01 Manager 문서 참조 최적화
- Manager 최초 REFS/DECISIONS에 확인된 관련 요구·설계·조사 경로와 절, 적용 계약·코드 위치, 결정 응답을 전달. 기존 next map/conventions, 지도의 갱신, 의존·승인 버전/해시 유지. 관련 절은 탐색 힌트이며 읽기 제한 아님. 공통 규칙 및 모든 적용 계약·완료 기준은 필수. 누락/대체/오래된 참조는 최신 원문 및 실제 코드 확인. 신규 ctx 파일/파서/명령 없음.
- Manager 11817→11935 B, 101→102행 (CRLF 상한 11971/109). 기존 M1 Manager 계약·필수 문구, 신규 참조 계약, frontmatter 불변 JS 대조 통과. TestAgentRules 신규 정적 검사 1개 작성. Python unittest 미실행(PENDING, M2 마감 CI). 실제 모델 E2E/토큰 절감 미검증. 제품 scheduler/설정/검증 gate 무변경. 중간 커밋 [skip ci].
- 다음 M2-02 각 역할 점진적 탐색, M2-03 누락/대체/동기화 회귀 및 M2 전체 검증. main 변경 없음.


## 2026-12-17 — M2-02 역할별 점진적 탐색 구현
- Implementer/Verifier/Architect/Researcher/Designer의 기존 탐색 절을 REFS/MAP 관련 절·코드 우선, 필요 시 추가 탐색으로 교체. 공통 규칙·모든 적용 계약·완료 기준 필수, 관련 참조는 읽기 제한 아님. 관례 및 사용자 지정 우선 유지. 누락/대체/오래된 참조 확인과 계약 충돌 보고.
- Implementer는 재작업 시 sync 우선, 신규는 필요한 문서가 없을 때 sync. Verifier는 대상 SHA에 맞는 계약 확인, 읽기 전용, sync/checkout/merge 금지, 전체 diff(큰 경우 구간별 전체 확인), 독립 탐색 및 강제 전체 테스트 유지. 설계 검토는 적용 계약/인수 기준 전부 확인. 나머지 역할의 쓰기/미리보기/공개 검색 경계 유지.
- Manager/공통/Explore 및 MAP 60행·CONVENTIONS 40행 기존 규약 유지. 새 컨텍스트 파일/파서/명령 없음. 변경 역할 frontmatter 동일 및 기존/신규 관련 계약 문구를 JS 정적 대조하여 통과. Manager 11935 B/102행, 공통 6470 B/61행(기존 상한 만족). 신규 TestAgentRules 검사 1개 작성. 역할 지침 자체는 안전 조건을 명시하면서 증가했으므로 토큰 절감은 실측 필요.
- Python unittest 미실행(PENDING, M2 마감 CI), 실제 모델 E2E/토큰 절감 미검증. 중간 커밋 [skip ci]. 다음 M2-03 누락/대체/동기화 및 역할별 회귀 검증, M2 마감 CI. main 변경 없음.


## 2026-12-17 — M2-03 문서 복구·동기화 회귀 / M2 마감 CI
- 기존 Manager/asterbraid-procedures에 문서 복구 연결: 대체 표시·누락·오래된 색인에서 실제 원문 찾기, 계약 모순 확인, 작성자/Manager 문의. integration에 문서 커밋 후 implementer sync, 충돌 시 기존 절차. Verifier는 대상 SHA에서 읽기 전용 확인, 불일치 시 Manager가 재작업/재제출/재배정, 이전 증거 재사용 금지. 별도 parser/ctx/명령 없음.
- 신규 TestDocumentContextRecovery 실제 CLI/Git 2개: 대체 문서가 worktree에 없을 때 sync 후 원문/대체 표시 수신, scheduler task 및 integration HEAD 불변, 새 제출 SHA와 이전 SHA 증거 거부; sync 충돌 경로 반환 및 상태/HEAD 불변. 임시 fixture 내 충돌 정리만 수행. 신규 정적 규약 검사 1개. 기존 문구/권한 frontmatter/예산 정적 확인. Manager 11962 B/102행, 공통 6470 B/61행. Python unittest 미실행.
- M2-01~03 구현 완료, 마감 CI를 이 커밋에서 [skip ci] 없이 실행. 실제 모델의 문서 선택/복구 및 토큰 절감은 미검증. scheduler/verify/integrate/state/Mod/설정/다른 템플릿 변경 없음. 다음 CI 5 job 및 로그 확인/결함 수정 후 M2 마감, M3-01. main 수정 없음.


## 2026-12-17 — M2 마감 완료
검증 HEAD `06cca26aed0c41e2551af0e9fb65203f38d4f711`, [run 50063264446](https://github.com/ZaRi1l/harness-templates/actions/runs/50063264446). 5개 job completed/success, 실제 로그 확인.
| 환경 | 결과 | 테스트 시간 |
|---|---|---:|
| Ubuntu 22.04 / Python 3.8 | 246 tests OK | 284.739s |
| Ubuntu 22.04 / Python 3.12 | 246 tests OK | 265.238s |
| Windows / Python 3.8 | 246 tests OK | 1070.362s |
| Windows / Python 3.12 | 246 tests OK | 988.041s |
| Claude Code Mod | 99 pass, 0 fail | 4.91s |

총 1083회 테스트 통과(환경 중복 포함). M2 신규 정적 검사 3개 및 실제 문서 sync/충돌 회귀 2개 통과. M0 출력량 fixture와 동일(혼합 status/brief 8002 LF B, 104행, 빈 brief 0 B). M2-01~03 자동화 검증 완료. 실제 모델 E2E/토큰 실측 미검증. 다음 M3-01. 문서 전용 [skip ci], main 수정 없음.


## 2026-12-17 — M3-01 status --brief 구현
- 변경 범위: sched.py cmd_status의 텍스트 출력 분기만. JSON early return 및 일반 status 행 포맷/출력, 기존 ready_now·pause/away/policy/decision/comments/anomalies/backlog/settings 경고 보존. brief는 빈 상태에도 통합 브랜치/슬롯/ready_now, 상태별 집계(COMPLETED/CANCELLED 0 포함), 모든 비종료 행(상한 없음), PREVIEW_FOLLOWUP ID만 표시한다. 원문은 기존 next.
- TestStatusBrief 신규 3개: 빈 초기화/JSON 우선/읽기 전용, 종료 및 혼합 상태와 retry/block 이유·승인 대기, 실제 통합 완료된 자동 승인 미리보기의 후속 수정 요청. 기존 M0 100+2 측정 fixture 유지. M3-03에서 경고 및 대량 회귀 확대.
- 정적 변경 범위 확인: cmd_status 텍스트 출력 외 코드 동일. scheduler 상태/스키마/marker/검증/통합 gate, 설정 및 역할 지침 변경 없음. 실제 Python 테스트/실측은 아직 미실행(PENDING, M3 마감 CI), 실제 토큰 실측 아님. 중간 커밋 [skip ci]. 다음 M3-02. main 변경 없음.


## 2026-12-17 — M3-02 조회·로그 소비 최적화
- Manager 일상 요약은 status --brief. 시작/recover, TaskStop/deps 종료 판단, 최종 cleanup/완료 확인은 상세 status 유지. 결정/증거/history 필요 시 JSON, 배정/후속 미리보기 next. polling 금지. 기존 procedures에 조회·로그 절 추가.
- Implementer/Researcher는 diff stat·관련 범위·오류 주변 우선, 필요 시 원문 확인. Verifier 전체 diff·강제 전체 테스트·실제 종료 코드/성공 기준/로그 원문 확인 유지. verify.py의 tail/log_path/Full log 및 정책, integrate.py, settings.json(SessionStart 기존 status --brief), 스케줄러 무변경. 원문 로그 삭제/새 wrapper 없음.
- 신규 TestAgentRules 정적 검사 1개. 기존 M1/M2 계약 문구 및 변경 frontmatter 동일성, 예산 정적 대조 통과. Manager 11923 B/102행(상한 11971/109), 공통 6470 B/61행. Python unittest 미실행(PENDING, M3 마감 CI); 실제 LLM E2E 및 토큰 실측 미검증. 중간 커밋 [skip ci]. 다음 M3-03 호환성/경고/대량 출력 회귀 및 마감 CI. main 변경 없음.


## 2026-12-17 — M3-03 출력 호환성/대량 회귀 및 M3 마감 CI
- TestStatusBrief에 125 READY + 의존 PENDING(행 상한 없음), 일시 중지/자리 비움/전체 위임/열린 결정·의견, 기존 SessionStart 설정의 status --brief 인수 동작 검사 추가. SessionStart 자체의 Claude Code 실제 실행이 아니라 설정/CLI 계약 검사.
- 기존 hook 경고, 장기 단계 이상, INDEX backlog 경고 테스트에서 brief 보존 검사 추가. M0 100 종료+2 활성 측정 fixture는 상세 8002 LF bytes/104행 및 빈 상세 138 bytes를 그대로 검증하고 brief 개별 행·집계·90% 이상 LF bytes 절감 조건, JSON 우선/상태·dashboard·HEAD 불변 검증 확대. 실제 측정값은 CI 로그 확인 전 미확정.
- M2 마감 대비 sched.py cmd_status 외 바이트 동일 확인. M3-03은 테스트·문서만 변경, 상태/스키마/marker/검증/통합 gate/설정 및 다른 템플릿 불변. M3-01~03 구현 완료, 실제 Python 테스트 미실행. [skip ci] 없이 push하여 5 job 마감 CI 실행. 실제 LLM E2E/토큰 실측 미검증.
- 다음: CI 결과/로그 확인, 실패 수정·재검증, M0/M3 동일 fixture 출력량 비교 후 마감, M4-01. main 수정 없음.


## 2026-12-17 — M3 마감 CI 실패 수정 / 재검증
- 최초 run [50067815229](https://github.com/ZaRi1l/harness-templates/actions/runs/50067815229), HEAD `5b2b1190e0d2fe88dca57b01b3bc70a2f0595535`. Ubuntu Python 3.12 로그: 253 tests, 2 failures. Mod 성공, 다른 job은 확인 시 진행 중. M3 완료 금지.
- 실패 1: completed auto-preview followup fixture의 integrate REJECTED. 코드 확인 결과 통합은 정확한 SHA의 전체 PASS 또는 cached SKIP 보고서를 요구하고 HTML-only 변경은 기본 검증 relevance 필터에서 SKIP 가능. 기존 테스트는 상세 REJECTED 이유를 출력하지 않아 이 경로가 원인이라는 판단은 코드 근거의 진단이며 재실행으로 확인 필요. 테스트에서 실제 verifier의 --force 전체 검증, PASS/scope/commit 확인, evidence READY_TO_MERGE 확인, 통합 오류 원문 assertion을 추가. Gate 무변경.
- 실패 2: 의존 작업은 READY로 등록되며 waiting_deps가 배정을 막는 기존 계약. fixture 기대값을 READY 126 + 실제 조사 필요 PENDING 1로 수정, 의존 작업이 ready_now에 없고 next waiting에서 선행 ID를 확인하며 모든 127개 비종료 행 보존 검증.
- 실패 run에서도 M0 동일 fixture 측정 통과: Linux 혼합 상세 8002 LF B/104행, brief 369 LF B/5행(95.39% B 감소); 빈 상세 138 B/2행, brief 178 B/3행(초기화 정보 확보). 최종 4환경 성공 후 확정. 실제 토큰 절감 아님.
- 수정 범위 테스트/문서만. 제품 코드·검증/통합 gate·설정·main 무변경. 새 커밋에서 [skip ci] 없이 전체 M3 재검증. Python 로컬 미실행. 기존 run은 concurrency 정책에 따라 취소될 수 있음. 새 CI 결과 확인 전 M4 진입 금지.


## 2026-12-17 — M3 마감 완료
검증 HEAD `3a1bfce4790c240e80193e1c4e0e1677ed94dcaa`, [run 50068876423](https://github.com/ZaRi1l/harness-templates/actions/runs/50068876423). 5개 job completed/success, 실제 로그 확인.
| 환경 | 결과 | 테스트 시간 |
|---|---|---:|
| Ubuntu 22.04 / Python 3.8 | 253 tests OK | 308.720s |
| Ubuntu 22.04 / Python 3.12 | 253 tests OK | 298.469s |
| Windows / Python 3.8 | 253 tests OK | 1099.224s |
| Windows / Python 3.12 | 253 tests OK | 814.259s |
| Claude Code Mod | 99 pass, 0 fail | 6.61s |

총 1111회 실행 통과(환경 중복 포함). 기존 실패 2개 수정 후 모두 통과. M3-01~03 자동화 검증 완료.
| Fixture | Mode | M0 LF B/행 | M3 LF B/행 | M3 Linux raw B | M3 Windows raw B |
|---|---|---:|---:|---:|---:|
| empty_initialized | status | 138/2 | 138/2 | 138 | 140 |
| empty_initialized | brief | 0/0 | 178/3 | 178 | 181 |
| 100_terminal_2_active | status | 8002/104 | 8002/104 | 8002 | 8106 |
| 100_terminal_2_active | brief | 8002/104 | 369/5 | 369 | 374 |

혼합 fixture brief LF bytes 95.39% 감소, 행 95.19% 감소. 빈 brief는 초기화 정보 보존을 위해 증가. 상세 status/JSON, 모든 활성 행, 후속 미리보기, 기존 경고 및 읽기 전용 검사 통과. 바이트/행 측정이지 실제 LLM 토큰 수치가 아님. 실제 모델 E2E/토큰 실측 미검증. 다음 M4-01. 문서 전용 [skip ci], main 수정 없음.


## 2026-12-17 — M4-01 공통·역할 지침 경량화
- 공통 및 6개 역할의 중복 역할 설명, 장황한 문장, 사례 부연 축약. Explore/기존 Skill/제품 코드 미변경. 공통 관련 문서 탐색 힌트와 계약 우선 명시, 지도/관례와 실제 코드 불일치와 계약 충돌 구분. 권한·검증·전체 테스트·독립 판정·사용자 결정·복구·산출물 저장 등의 핵심 규칙은 상시 지침에 유지.
- CRLF 보정 바이트 비교 (M3→M4-01):
  - asterbraid.md: 6470→6191 B (61→60행)
  - agents/manager.md: 11923→11776 B (102→102행)
  - agents/implementer.md: 4880→4555 B (40→39행)
  - agents/verifier.md: 7045→6686 B (55→55행)
  - agents/architect.md: 3535→3211 B (31→30행)
  - agents/researcher.md: 3826→3607 B (33→32행)
  - agents/designer.md: 1997→1873 B (24→24행)
- 8개 상시 지침 합계 40099→38322 B. 기준 M0 36926 B와는 별도 비교 필요. 실제 토큰 수치 아님.
- 기존 TestAgentRules의 핵심·M1~M3 문구 및 역할별 frontmatter 불변, Manager/공통 예산을 JS 정적 대조하여 통과. 기존 테스트 변경/완화 없음. Python unittest 실제 실행 PENDING(M4 마감 CI), 실제 모델 E2E 미검증. 중간 커밋 [skip ci], main 변경 없음. 다음 M4-02 기존 Skill 활용과 부가 설명 분리.


## 2026-12-17 — M4-02 기존 Skill 활용
- Manager의 긴 load/decide/note 예시만 기존 asterbraid-procedures의 명령 예시 절로 이동. 필수 입력·결정/검증/배정 규칙은 상시 유지, 명령 도움말 및 해당 절 필요 시 참고. 승인된 preview 기준(최신판 아님) 명시. 끝 보고의 중복 항목은 기존 절 참조로 축약.
- Architect/Designer의 이미 preloaded Skill에 있는 파일 형식·선택표·보고 설명만 줄이고, 계약·인수 기준·의존·저장 실패·권한·승인 금지 등 핵심 유지. architecture-design에 지정 산출물 경로 우선 및 시각 명령 보존. 신규 Skill/엔진/의존성/모델/frontmatter 변경 없음(기존 procedures description은 실제 사용 절에 맞춤).
- CRLF 보정 바이트 비교:
  - agents/manager.md: 11776→11576 B
  - agents/architect.md: 3211→3031 B
  - agents/designer.md: 1873→1808 B
  - skills/asterbraid-procedures/SKILL.md: 10818→11633 B
  - skills/architecture-design/SKILL.md: 4126→4156 B
- 8개 상시 지침 합계 38322→37877 B, 비교 M0 36926 B. 위 8개+관련 기존 Skill 3개 합계 57047→57447 B. Skill이 로드될 때는 비용이 발생하며 preloaded Skill도 포함해서 실제 E2E에서 측정할 것.
- 기존 TestAgentRules 계약 문구/예산/역할 frontmatter 정적 대조 통과, 예시 이동과 핵심 유지 신규 정적 검사 1개 작성. 실제 Python 실행 PENDING(M4 마감 CI), 실제 토큰/모델 E2E 미검증. 기존 tests 완화 없음. 중간 커밋 [skip ci]. 다음 M4-03 installer/모델/사용자 변경 보존 확인 및 마감 CI. main 변경 없음.


## 2026-12-17 — M4-03 설치·모델·사용자 수정 보존 / M4 마감 CI
- installer plan/model_parts/model_matches_lock/apply/restore 및 model_config의 실제 경로 검토. 모델만 바꾼 기존 agent는 새 본문+기존 모델로 업데이트, 본문까지 바꾼 agent는 기본 keep(직접 비교·합침). 강제 replace는 사용하지 않는다. 기존 설치/rollback/preset/설정 테스트 유지.
- 신규 TestModelFileConfig 회귀 1개: 임시 구버전 본문 fixture 설치 → 실제 CLI의 4종 preset 및 혼합 모델 선택 → 사용자 본문 추가 → 현재 M4 본문/Skill로 기본 update 계획 및 적용 → 모델·사용자 본문·설정 보존, 갱신 대상 본문 정확히 일치(개행 정규화), 재실행 멱등성, rollback으로 원래 파일·lock/모델 복구. 네트워크·실제 프로젝트 변경 없음.
- M3 마감 이후 변경 범위 확인: 역할/공통/기존 Skill 지침·테스트·HANDOFF만. installer/model_config/settings/scheduler/verify/integrate/Mod 및 다른 템플릿 코드 변경 없음. M4-01~03 구현 완료, 전체 CI [skip ci] 없이 실행. 실제 Python 테스트는 아직 미실행. M4-02 기준 상시 지침 37877 B(M3 40099 B, M0 36926 B); 실제 LLM 토큰 절감·E2E 미검증. 다음 CI 5 job 및 로그 확인, 실패 수정/재검증 후 M4 마감 → M5-01 전체 설계·코드 검토. main 수정 없음.


## 2026-12-17 — M4 마감 완료
검증 HEAD `d93e2c86c7f9711ff6f0d99be6f6e4a78efb0d85`, [run 50076174139](https://github.com/ZaRi1l/harness-templates/actions/runs/50076174139). 5개 job completed/success, 실제 로그 확인.
| 환경 | 결과 | 테스트 시간 |
|---|---|---:|
| Ubuntu 22.04 / Python 3.8 | 255 tests OK | 276.221s |
| Ubuntu 22.04 / Python 3.12 | 255 tests OK | 276.371s |
| Windows / Python 3.8 | 255 tests OK | 784.659s |
| Windows / Python 3.12 | 255 tests OK | 1111.908s |
| Claude Code Mod | 99 pass, 0 fail | 4.23s |

총 1119회 실행 통과(환경 중복 포함). 기존 Skill 예시 이동/핵심 지침 및 실제 installer·model preset·혼합 선택·사용자 본문 keep·롤백 회귀 통과. M4-01~03 자동화 검증 완료. 4개 환경에서 혼합 status 8002 LF B/104행, brief 369 LF B/5행 유지. 실제 모델 E2E 및 실제 토큰 미검증. 다음 M5-01. 문서 전용 [skip ci], main 변경 없음.


## 2026-12-17 — M5-01 전체 설계·코드 검토
- Rev.4/Rev.5 및 M0~M4 변경 비교. [전체 검토](M5_REVIEW.md)에 영역별 근거·발견·한계 기록. sched.py cmd_status 바깥 기준 소스와 바이트 동일, 기존 상세/JSON/경고 및 검증/통합/설치/모델 코드 변경 없음.
- 발견: 예시 marker 복사 방지, approved 버전의 실제 file/sha256(.htm 지원) 및 approval 일치 확인, 기존 load 예시의 불완전 JSON. 지침/기존 Skill 및 테스트를 수정. 실제 CLI .htm 승인/배정 회귀 1개, 정적 JSON/미리보기 지침 회귀 1개 추가. 사용자용 README/DESIGN 갱신.
- Manager 11653 B/102행, 공통 6191 B/60행, 역할 frontmatter 유지. M4 CI 통과 후 변경은 아직 실제 Python 미실행, 중간 [skip ci]. M5-02 최종 전체 CI 수행 후 판정. 실제 모델 E2E와 토큰 실측 미검증. main 변경 없음.


## 2026-12-18 — M5-02 최종 자동화 회귀 실행 요청
- M5-01 수정 HEAD `e50aec0eb9376ef7a5ba939f70e30812cd63d397` 기준 재확인. 기준 소스 `7a64f331d4d2855d572a96876f9660cc00361647`와 변경 파일 비교: 허용 범위 밖 없음. 모든 7개 agent frontmatter 원문 동일(모델/도구/격리/skills 등). 기존 workflow 그대로 사용. M4의 실제 1119회 통과 및 출력량 실측은 이전 코드 기준이며 최종 수정은 별도 검증 필요.
- 이번 커밋은 HANDOFF만 갱신하고 [skip ci] 없이 push하여 정확한 최종 소스에 전체 CI를 실행한다. Ubuntu 22.04 및 Windows latest, Python 3.8/3.12 unittest 전체와 Claude Code 2.1.331 Mod validate/test. 신규 .htm 승인/배정 회귀 및 JSON 예시/승인 참조 지침 검사도 포함.
- 상태: CI 실행 요청(PENDING). 실제 완료/성공 여부·테스트 수·실측 로그는 실행 결과 확인 후 기록한다. 실패 시 원인 분석·수정·전체 재검증. 결과 확인 전 M5-02 완료 처리 및 출시 검증 완료 금지. M5-03 실제 모델 E2E는 별도 인증/실행 환경 필요, CI Mod 테스트를 모델 E2E로 간주하지 않는다. main 수정 없음.


## 2026-12-18 — M5-02 최종 CI 완료 / M5-03 실행 환경 점검
검증 HEAD `f2eeeb6c84c0bcb200f92f9f3d8e69c0a33aa899`, [run 50083435565](https://github.com/ZaRi1l/harness-templates/actions/runs/50083435565). 5개 job completed/success, 실제 로그 확인.
| 환경 | 결과 | 시간 |
|---|---|---:|
| Ubuntu 22.04 / Python 3.8 | 257 tests OK | 299.466s |
| Ubuntu 22.04 / Python 3.12 | 257 tests OK | 293.076s |
| Windows / Python 3.8 | 257 tests OK | 831.749s |
| Windows / Python 3.12 | 257 tests OK | 918.550s |
| Claude Code Mod | 99 pass, 0 fail | 3.87s |

총 1127회 실행 통과(환경 중복 포함), 신규 .htm 및 JSON 예시 검사 모두 통과. 혼합 상세 8002 LF B/104행, brief 369 LF B/5행 유지. M5-02 완료.
- M5-03: 환경 실제 점검에서 claude/gh 없음, 직접 GitHub DNS 실패, 지정 인증/라우팅 환경 변수 미설정. 실제 모델 E2E 0회, BLOCKED. 모델 인증을 가정하거나 비밀을 노출하거나 유료 호출을 대신 실행하지 않는다.
- [M5_E2E_RUNBOOK.md](M5_E2E_RUNBOOK.md): 정확한 baseline/candidate SHA, 별도 프로젝트 fixture/정답, 8개 시나리오, 동일 모델·캐시 조건/반복, 전체 사용량 및 품질 기록 계약을 준비. 실행 절차 자체는 아직 실제 CLI로 검증하지 않았다. 사용자 환경에서 수행 후 결과 필요.
- 다음: M5-04 기존 실측 바이트 및 검증 결과 분석 가능, 실제 토큰 비교는 BLOCKED 유지. M5-05 최종 보고에서 자동화 검증 완료와 실제 모델 검증 미완료 구분. 이번 커밋 문서만 [skip ci], main 수정 없음.


## 2026-12-18 — M5-04 효율 비교 (부분 완료)
- [M5_EFFICIENCY_ANALYSIS.md](M5_EFFICIENCY_ANALYSIS.md) 작성. M0/최종 CI 실제 로그 재확인 및 기준/최종 SHA 지침·Skill 원문 직접 재측정. 혼합 brief 8002→369 LF B(95.39% 감소), 104→5행. 빈 brief 증가 및 상세 유지도 기록.
- 상시 8개 파일 36926→37954 CRLF B(+2.78%; M3 40099 대비 -5.35%), 관련 Skill 4개 포함 57835→63943 B(+10.56%). 역할별 증감과 공통 지침/Skill 로딩 한계 명시. Python 테스트 237→257, Mod 99 유지; 환경 중복 실행 1047→1127, 양쪽 5/5 성공. 실제 모델 효율/품질로 해석하지 않음.
- M5-04 대리지표 분석 완료, 실제 동일 조건 모델 토큰/비용/품질 비교는 M5-03 인증 환경 부재로 BLOCKED. 실제 토큰 수치·절감률 미확인, 롤백 여부는 E2E 결과 기준. M5-05 최종 보고 다음. 문서 전용 [skip ci], main 변경 없음.


## 2026-12-18 — M5-05 최종 개발 보고 및 브랜치 작업 마감
- [FINAL_REPORT.md](FINAL_REPORT.md) 작성. 20개 중 18개 완료(90%), M5-03 BLOCKED, M5-04 부분 완료. M0~M4 및 M5-01/02/05 완료. 제품 구현 및 최종 자동화 CI 완료, 실제 모델 출시 검증 미완료.
- 최종 검증 SHA `f2eeeb6c84c0bcb200f92f9f3d8e69c0a33aa899` / CI 50083435565 5/5 success, 257×4+99=1127회 성공. 이후 변경은 개발 문서만. main `7a64f331d4d2855d572a96876f9660cc00361647` 유지, 병합/배포 없음.
- 실측 혼합 brief 8002→369 LF B(-95.39%); 상시 지침 36926→37954 B(+2.78%); 관련 Skill 포함 57835→63943 B(+10.56%). 토큰/비용/모델 품질 미측정.
- 남은 작업: 사용자 인증 환경에서 M5_E2E_RUNBOOK.md의 동일 조건 실제 E2E, 누적 사용량·품질 비교 후 M5-03/04 결과 기록 및 출시 판단. 별도 프로젝트에서 시험, 강제 replace/gate 우회 금지. 현재 개발 브랜치 작업 마감(문서 전용 [skip ci]).


## 2026-12-18 — 회사 E2E 전 마지막 점검 및 CI 재실행 요청
- [E2E_CHECKLIST.md](E2E_CHECKLIST.md) 추가. 최종 CI 이후 변경은 개발 기록 문서뿐임 확인, manager/implementer/verifier/절차 및 cmd_status 재검토. 제품 변경 없음, main 유지. 사용자가 마지막 전체 검증을 요청하여 문서 커밋으로 기존 5-job CI 재실행(결과 확인 전 새 실행 성공으로 표시하지 않음).
- 별도 다운로드 보조 스크립트 reviewed 버전: 새 Git 저장소 및 root/필수 설치 파일 확인 추가. 로컬 Python 문법·unittest 3개 통과, 실제 Git/모의 설치기로 setup 검증. 직접 GitHub DNS 실패, Claude Code/인증 환경 부재는 재확인. 실제 템플릿 설치와 모델 E2E 미실행. M5-03 BLOCKED, M5-04 부분 완료 유지.

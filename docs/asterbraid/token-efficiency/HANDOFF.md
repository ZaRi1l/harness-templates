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

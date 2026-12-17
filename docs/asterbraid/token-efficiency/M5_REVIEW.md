# M5-01 전체 설계·코드 재검토 (2026-12-17)

검토 기준: Rev.4 DESIGN/IMPLEMENTATION_PLAN 및 Rev.5 FINAL_CODE_REVIEW. 검토 HEAD `c7f6fef6d4823e92ad95cdc47a744835707c97aa` (M4 CI 통과 코드 + 마감 문서). 실제 검토·수정한 범위만 기록한다.

| 영역 | 근거 및 판정 |
|---|---|
| M1 최초/재작업 | cmd_next/start/marker/transition/criteria_version과 manager/implementer/절차 대조. 반환 marker 예시 규격 일치 확인, 복사 금지 명시. 승인 번호에 해당하는 실제 버전/해시 참조 명시. 기존 M1 CI/실제 retry 증거 회귀 유지. |
| M1 결과/복구 | 실제 submit/evidence 상태, 모든 차단 결함, 원문 복구, 일반 done과 close 차이 확인. 정적 지침 검사이며 모델 행동 미확인. |
| M2 | 역할별 관련 참조 힌트·전체 적용 계약·sync/읽기 전용 검증, M2 실제 문서 교체/충돌/증거 회귀 유지. |
| M3 | 기준 소스 대비 cmd_status 밖 sched.py 바이트 동일. 상세 행 포맷·JSON early return·warning suffix·ready_now 유지. 종료 상태만 제외하고 PREVIEW_FOLLOWUP 별도 출력. M3/M4 CI 369 LF B/5행 vs 8002/104 실측. |
| M4 | 모델/권한/도구/격리 frontmatter 및 installer/model_config/settings/verify/integrate/sched_rules/store/view/Mod 미수정(비교 범위 확인). 기존 keep 및 모델 보존 테스트 통과. 새 엔진·의존성 없음. |
| 발견 1 | Manager의 예시 marker가 실제 marker() 형식과 일치하나 예시 복사 가능성 방지 필요. 복사 금지와 approved 번호에 대응하는 versions 항목 명시. |
| 발견 2 | preview-workflow의 verifier 지침이 vN.html로 하드코딩되어 실제 .htm 등록 경로 누락 가능. 기록된 approved 버전의 file/sha256, approval 일치 및 파일 해시 검사로 변경. 실제 .htm 등록/승인/배정 CLI 회귀 1개. |
| 발견 3 | 기존 명령 예시가 유효 JSON이 아닌 키 나열. 실제 JSON 예시로 교체, 필수 값/선택 값 안내 보존. 정적 검사에 JSON parse 및 미리보기 계약 추가. 기존 예시 보존 테스트는 개선된 예시로 갱신(완화 아님). |
| 문서 | 계획의 사용자용 README/DESIGN 설명 추가. 개발 기록은 설치 대상 밖. |
| 한계 | 실제 모델 E2E 및 input/output/cache/token 사용량 미실행. M4의 CI는 수정 전 HEAD 검증이며 이 수정은 M5-02 CI 대상. 로컬 Python 미실행. 정적 검토로 모든 결함 부재를 보장하지 않는다. |

Manager 11653 CRLF B/102행(상한 11971/109), 공통 6191 B/60행(6474/61). 기존 역할 frontmatter 및 핵심 gate 유지. 최종 자동화 CI 통과 전 출시 검증 완료 금지. 다음 M5-02.

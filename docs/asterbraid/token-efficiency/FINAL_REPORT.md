# Asterbraid Token Efficiency — 최종 개발 보고서
2026-12-18 | Rev.4 설계 / Rev.5 검토 기준 | 개발 브랜치 `feat/asterbraid-token-efficiency`

## 1. 최종 판정
**제품 변경 구현 및 자동화 회귀 검증 완료. 실제 모델 검증은 보류.** 계획 20개 중 18개 완료, M5-03 BLOCKED 1개, M5-04 부분 완료 1개. 완료율 90%는 작업 항목 기준이며 실제 모델 품질·효율 달성률이 아니다. 개발 브랜치의 문서 및 코드 작업은 여기서 마감하되, 실제 E2E와 토큰 비교 없이 출시 검증 완료/전체 목표 달성을 선언하지 않는다.

기준 소스 `7a64f331d4d2855d572a96876f9660cc00361647`; 최종 자동화 검증 소스 `f2eeeb6c84c0bcb200f92f9f3d8e69c0a33aa899`; 보고 직전 HEAD `c4d79d69771088ddd69d4db59a1d59844f36348b`. 최종 CI 이후 변경은 이 개발 기록 폴더의 문서뿐이다. main은 기준 SHA 그대로 유지. 병합·배포·설치 대상 업무 프로젝트 변경 없음.

## 2. 구현 결과
| 영역 | 변경 및 근거 |
|---|---|
| M1 통신 | 실제 marker, 최초 GOAL/PATHS/FORBID/CRITERIA/REFS/DECISIONS, 역할별 결과, 유효 문맥에만 Delta, 전체 지시 복구. 자연어 규약이며 새로운 파서/거부 gate 없음. |
| M2 탐색 | MAP/REFS/CONVENTIONS 관련 범위 우선, 필수 계약·완료 기준 및 전체 검증 유지. 누락/대체 문서 복구와 구현자 sync, verifier 읽기 전용. |
| M3 출력 | sched.py cmd_status의 brief 텍스트 분기에서 종료 작업 집계, 모든 미종료 행과 후속 미리보기 및 경고 표시. 일반 status/JSON 계약 및 영속 상태 유지. |
| M4 지침 | 부가 설명 축약·기존 Skill 활용. 핵심 권한/검증/복구 규칙 유지. 사용자 지정 모델·본문의 installer keep/update/rollback 회귀 보강. |
| M5 검토 | 예시 marker 복사 방지, 승인 버전의 실제 file/hash(.htm 포함), 유효 JSON 예시. README/DESIGN 사용자 설명 추가. |

기준 소스 대비 제품 실행 코드 변경은 sched.py cmd_status 출력 분기뿐이다. 7개 에이전트 frontmatter, model_config.py, settings.json, verify.py, integrate.py, sched_rules/store/view, installer, Mod, workflow와 다른 템플릿은 변경하지 않았다. 상세 근거는 [M5_REVIEW.md](M5_REVIEW.md), 단계별 기록은 [HANDOFF.md](HANDOFF.md).

## 3. 자동화 검증
| 환경 | 최종 결과 |
|---|---:|
| Ubuntu 22.04 / Python 3.8 | 257 OK |
| Ubuntu 22.04 / Python 3.12 | 257 OK |
| Windows latest / Python 3.8 | 257 OK |
| Windows latest / Python 3.12 | 257 OK |
| Claude Code 2.1.331 Mod | 99 pass, 0 fail |
| 합계(환경 중복 포함) | 1127회 성공, 실패 0 |

[최종 CI 50083435565](https://github.com/ZaRi1l/harness-templates/actions/runs/50083435565): 5/5 success. M0 기준 [50047066288](https://github.com/ZaRi1l/harness-templates/actions/runs/50047066288) 237×4+99=1047회 성공. Python 테스트 20개 증가. M3 초기 신규 테스트 2개 실패는 기존 계약에 맞는 fixture와 강제 전체 검증으로 수정했으며 [재검증 50068876423](https://github.com/ZaRi1l/harness-templates/actions/runs/50068876423) 및 이후 M4/M5 전체 CI 통과. 테스트 완화나 제품 gate 우회 없음. 프롬프트 정적 검사와 CLI/Mod 테스트는 모델 행동 E2E를 대체하지 않는다.

## 4. 실제 측정 및 한계
| 지표 | 기준 | 최종 | 변화 |
|---|---:|---:|---:|
| 혼합 fixture brief LF bytes | 8002 | 369 | -95.39% |
| 혼합 fixture brief 행 | 104 | 5 | -95.19% |
| 동일 fixture 상세 LF bytes | 8002 | 8002 | 동일 |
| 빈 상태 brief LF bytes | 0 | 178 | 초기화 정보 표시 |
| 상시 지침 8개 CRLF 보정 B | 36926 | 37954 | +2.78% |
| 공통+Manager 파일 합계 B | 18415 | 17844 | -571 B |
| 상시 지침+관련 Skill 4개 합계 B | 57835 | 63943 | +10.56% |

상태 조회 혼합 fixture는 종료 100개/활성 2개에서 조회 1회 기준, 모든 4개 환경에서 동일 LF 수치. M3 대비 상시 지침은 40099→37954 B(-5.35%). 최초 대비 증가한 규약 및 Skill 로딩 비용과 감소할 가능성이 있는 메시지/조회/재작업 비용을 함께 평가해야 한다. 파일 바이트·출력 행 수는 실제 모델 토큰이나 세션 비용이 아니다. 실제 입력/출력/캐시 생성·읽기·비용, 완료율·결함 탐지·재작업 비교는 모두 미측정. [상세 효율 분석](M5_EFFICIENCY_ANALYSIS.md).

## 5. 작업 단위 마감
| ID | 작업 | 결과 |
|---|---|---|
| M0-01 | 브랜치·환경 확인 | 완료 |
| M0-02 | 기준선 테스트 | 완료 |
| M0-03 | 출력·지침 기준 측정 | 완료 |
| M1-01 | 최초 지시 고정 필드 | 완료 |
| M1-02 | 역할별 결과 | 완료 |
| M1-03 | 재작업·복구 | 완료 |
| M2-01 | 관련 문서 참조 | 완료 |
| M2-02 | 점진적 탐색 | 완료 |
| M2-03 | 누락·충돌·sync 회귀 | 완료 |
| M3-01 | brief 출력 | 완료 |
| M3-02 | 조회·로그 지침 | 완료 |
| M3-03 | 호환성·대량 작업 회귀 | 완료 |
| M4-01 | 상시 지침 경량화 | 완료 |
| M4-02 | 기존 Skill 활용 | 완료 |
| M4-03 | 설치·모델 보존 | 완료 |
| M5-01 | 전체 설계·코드 검토 | 완료 |
| M5-02 | 최종 자동화 CI | 완료 |
| M5-03 | 실제 모델 E2E | BLOCKED — 0회, 실행 절차 준비 |
| M5-04 | 효율 비교 | 부분 완료 — 대리지표 실측/분석, 실제 토큰 비교 BLOCKED |
| M5-05 | 최종 보고·마감 | 완료 |

## 6. 남은 일과 사용 전 검증
- 현재 실행 환경에서 실제 Claude Code CLI 및 인증/라우팅 환경 부재, 직접 GitHub DNS 실패로 모델 실행 불가. E2E는 0회이며 사용자 소유 인증 환경에서만 비용을 승인하고 실행한다. [M5_E2E_RUNBOOK.md](M5_E2E_RUNBOOK.md)에 기준/최종 SHA, 동일 fixture, 외부 판정, 8개 시나리오, 동일 설정·캐시 조건의 반복 비교 방법을 준비했다. 절차 자체도 실제 CLI에서 아직 검증되지 않았다.
- 별도 테스트 프로젝트에서 먼저 E1/E2/E4/E5/E7 및 E3/E6/E8을 검증한다. baseline/candidate 동일 실제 모델·조건으로 각 조건 최소 3회(비용 허용 범위), 누적 사용량과 품질 지표를 기록. 실제 결과를 받아 M5-03/04를 갱신한다.
- 권한/gate 위반, 심은 결함 false PASS, 품질 저하가 확인되면 해당 규약 재검토/롤백. 실측 전 총 토큰 절감이나 비용 절감 보장 금지. 기존 프로젝트에 바로 강제 replace하지 않는다.
- 이후 배포 여부는 사용자가 결정한다. main 병합은 이번 작업 범위 밖이다.

## 7. 문서 색인
[설계](DESIGN.md) · [구현 계획](IMPLEMENTATION_PLAN.md) · [Rev.5 검토](FINAL_CODE_REVIEW.md) · [전체 검토](M5_REVIEW.md) · [E2E 실행 절차](M5_E2E_RUNBOOK.md) · [효율 분석](M5_EFFICIENCY_ANALYSIS.md) · [인수인계](HANDOFF.md)

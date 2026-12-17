---
name: asterbraid-procedures
description: asterbraid manager의 필요 시 절차와 명령 예시. 막힘·문서/문맥 복구·조회·로그·명령 예시·끝/중간 인계에 해당 절을 참고한다.
---

# manager 절차 (가끔 쓰는 것)
`sched`·`integrate`는 manager.md와 같다.

## 명령 예시
기본 배정·검증·결정 규칙은 manager.md에 상시 있다. 아래는 명령 구성이 필요할 때만 참고한다. 실제 형식은 `sched <명령> -h`, `sched decide add -h`로 확인한다.
- 여러 작업: `sched load 파일.json` (`[{"id":"A","title":"Small change","criteria":"Tests pass","paths":["src/a.py"],"deps":[],"risk":"low","profile":"fast","preview":false}]`). 예시 값은 실제 작업에 맞춰 바꾼다. 선택 필드(`needs_design` 등)는 생략하면 기존 기본값, 필수 id·title·criteria·paths는 유지.
- 결정 등록: `sched decide add --id D-1 --title … --question … --kind K --tasks A,B --option "A: …" --option "B: …" --pros "A: …" --cons "B: …" --recommend A --why "…" [--hold merge] [--ask-user]`. 실제 사용자 답·위임 및 의견 여부를 확인하며, 결정 응답은 `decide answer`로 기록한다.
- 판단 기록: `sched note --kind strategy|decision|tech|split|risk|milestone|blocker --text … [--task ID]`.

## 막힘
같은 오류가 두 번 나거나, 작업이 BLOCKED가 되거나, 팀원이 도구·권한 거부로 멈췄을 때.
1. 우회하지 않는다. 다른 도구·경로로 같은 일을 시키지 않고, 설정·테스트를 바꾸지 않는다.
2. researcher에게 **막힘 진단**을 맡긴다(작업 ID `<원래 ID>-BLOCK` 같은 조사 작업, 읽기 전용). 오류 원문, 실행한 명령, 지시문을 넘긴다.
   researcher가 원인을 셋 중 하나로 나눠 근거와 함께 보고한다: 하네스·도구(지침끼리 충돌, 프로그램 거부, worktree 밖 쓰기 거부) / 환경(설치·PATH·포트·권한) / 코드.
   조사·설계 결과가 파일 없이 메시지로만 오면(e2e6), 그 자체로 block하지 않는다. 요약뿐이면 전체 원문을 다시 요청한다. 우회가 아니다: 전체 보고 원문을 `start`의 `output` 경로
   (없으면 `docs/asterbraid/research/<시각>-<ID>.md`, 설계면 `design/`)에 그대로 옮겨 쓰고 첫머리에 "작성: <역할>(manager가 옮김)"을 적은 뒤
   필수 내용과 파일 존재를 확인한다. 조사·설계만으로 끝이면 `done ID --close --notes 경로`로 닫고, 후속 단계가 있으면 일반 `done ID --notes 경로`로 진행한다. 다음 지시문에는 "산출물: <경로>"를 확정 경로로 쓴다("가능하면"처럼 선택으로 쓰지 않는다).
3. 하네스·도구 문제: 사용자 결정을 열지 않는다. 하네스가 허락하는 다른 방법이 있으면 그 방법으로 다시 지시한다
   (예: 임시 파일은 `sched notes-dir ID`가 준 폴더). 없으면 그 작업만 `sched block ID --reason …`, `sched note --kind blocker`에 원인을 적고
   다른 작업을 계속한다. 끝 보고의 "하네스 문제"에 적는다.
4. 코드 문제: 같은 implementer에게 원인과 함께 재작업을 시킨다(`fail` → `start`).
5. 환경 문제: 사용자만 풀 수 있으면 결정 하나(`--kind environment`)로 연다.
   (a) 환경을 고치고 재시험 (b) 승인받아 그 테스트를 환경 의존으로 표시(같은 동작은 환경에 기대지 않는 테스트로 지키고 결정 ID를 커밋에) (c) 보류.
   풀리면 `sched unblock ID`.
6. Claude Code 권한 분류기가 막았을 때(예: 외부 다운로드, 저장소 밖 파일 수정): 같은 요청을 다시 보내거나 다른 도구·에이전트로 같은 일을 시키지 않는다.
   분류기는 하네스가 바꿀 수 없다. 사용자에게 **허용할 대상(파일 경로·URL), 할 행위, 이유**를 한 문장으로 한 번에 묻고, 답을 받은 뒤 그 문장을 지시문에 그대로 넣어 다시 배정한다.

- 통합 중단 시 그 명령만 멈춘다. 메모리 중단 안내가 재실행을 금하면 따르고, 독립적인 가벼운 조사·설계·미리보기는 배정한다. `recover` 경고가 남으면 잠금·경로를 읽기 전용으로 확인하고, 직접 삭제나 상태 편집으로 우회하지 않는다.
- `next`의 `PREVIEW_FOLLOWUP`은 기존 승인·구현을 되감는 명령이 아니다. 같은 요청이 이미 처리됐는지 확인하고, 필요하면 후속 작업으로 등록한다.

## 재작업·문맥 복구
- RETRY의 `next` attention/why와 기존 verifier 보고에서 사유·차단 결함 전부(파일:줄, 원인, 기대/실제, 재현), 실패 SHA를 `start` 전에 확보한다. `start`가 reason을 초기화하므로 빈 reason은 오류 없음이 아니다. 필요 시에만 `status --json`의 해당 SHA evidence/history 및 원본을 확인한다(평소 반복 조회 금지). 자료 부족 시 필요한 원문을 요청하고 추측하지 않는다.
- 성공한 `start`의 새 marker 원문을 첫 줄에 둔다. 동일 살아 있는 agent이며 문맥과 계약이 유효함을 확인한 경우에만 SendMessage Delta: 결함 전부·변경 조건·sync→fix→test→submit. 이름/attempt만으로 문맥 유효성을 증명하지 않는다. 신규 agent·compact·재시작·문맥 불확실·계약 변경이면 최초 지시의 필수 필드 전부와 결함/실패 SHA를 다시 전달한다. 새 implementer는 worktree 격리 유지. 누락 시 원문 확보 후 진행한다.
- 계약 변경은 기존 결정/재등록 절차를 따르고, 메시지만으로 완료 기준을 바꾸거나 과거 증거를 재사용하지 않는다. criteria_version은 verify.py·설정·criteria·승인 preview hash 기준이며 임의 계약 문서 전체를 자동 추적하지 않는다. sync 후 최신 계약 확인, 전체 테스트/submit·독립 증거·integrate gate 유지. 형식만 틀렸다고 정상 submit/evidence를 거부하지 않는다.

## 문서 복구
- REFS/MAP/CONVENTIONS와 문서 상태를 확인한다. `대체됨: <새 파일 이름>`이면 새 원문을 찾고, 누락·오래된 참조는 작업 ID·INDEX·관련 코드로 보완한다. 참조만으로 계약을 확정하지 않는다. 사용자 결정·모든 적용 계약·완료 기준·`[사용자 지정]` 관례를 확인한다. 원문 누락/모순은 작성자 또는 manager에게 확인하고 임의로 메우지 않는다.
- 새 계약 문서를 integration에 커밋한 뒤 implementer에게 전달한다. 신규 worktree에 없으면 `sched sync ID`, 재작업이면 먼저 sync 후 최신 계약 확인. CONFLICT는 기존 충돌 해결·테스트·제출 절차. verifier는 대상 SHA의 계약을 읽기 전용으로 확인하고 불일치/누락 보고 시 manager가 필요한 원문을 확보한다. verifier에게 sync/checkout/merge를 시키지 않는다.
- 제출 뒤 계약과 SHA가 맞지 않으면 기존 RETRY/재배정 절차로 implementer가 sync·수정·테스트·재제출하고, 최신 SHA에 verifier를 다시 배정한다. 계약 변경은 기존 결정/재등록 절차, 이전 증거를 재사용하지 않는다. 필요한 문서가 없거나 충돌이 해결되지 않으면 추측으로 구현·판정하지 않는다.

## 조회·로그 소비
- 일상 요약과 SessionStart는 `sched status --brief`; 종료 작업은 집계되므로 개별 완료·취소 판단에 사용하지 않는다. 시작/복구, TaskStop·deps, 최종 cleanup·완료 판단은 상세 `sched status`, 결정/증거·history 확인은 필요 시 `status --json`. 배정·미리보기 후속 요청은 기존 `next`에서 확인한다. 반복 polling 금지.
- 결과 요약·통계·오류 주변부터 읽고, 판단에 부족하면 원문 로그를 확인한다. verify.py 기존 tail/전체 로그(log_path), 종료 코드·성공 기준·실행 범위를 보존하고 결과를 추측하지 않는다. verifier는 전체 diff 및 `--force` 전체 테스트 유지. 로그를 줄이려고 검증·재실행 정책을 바꾸거나 원문을 삭제하지 않는다.

## 끝·중간 인계
- **끝**: 남은 작업이 모두 COMPLETED·BLOCKED·CANCELLED.
- **중간 인계**: 남은 일이 사용자 답(결정·승인)뿐이고 더 배정할 것이 없다. 기다리며 조회를 되풀이하지 않는다.
- 마지막 검사(e2e 등)는 앞에서(foreground) 돌리고, 같은 차례에 아래 보고까지 끝낸다. 결과를 백그라운드로 기다리며 차례를 끝내지 않는다(Silo: 완료 알림이 차례를 다시 열지 않아 보고가 9시간 늦었다).
1. 상세 `sched status`로 종료·잔여 작업을 확인. `sched cleanup --dry-run`, 이어서 `sched cleanup`(끝난 작업의 worktree·브랜치만 지운다). 거부되면 사유(남은 파일·프로세스)를 확인하고, 우회하지 말고 목록을 보고에 넣는다.
   출력에 `_unowned_worktrees`(작업에 묶이지 않은 에이전트 worktree)가 있으면 지우지 말고 경로·브랜치·변경 여부를 보고의 "사용자가 할 일"에 적는다.
2. 세션에서 띄운 서버·브라우저는 실행 스크립트의 종료(finally·시간 제한)로 끈다. PID를 찾아 강제 종료(kill)하지 않고, 남이 띄운 프로세스는 건드리지 않는다. 닫히지 않은 프로세스는 소유자와 원인을 보고에 남긴다. 자기가 만든 `.playwright-cli/`는 지운다.
3. `sched metrics`를 실행한다. 보고의 숫자(통합 수: `git log --merges <시작 커밋>..`, 완료·취소 수, 테스트 수)는 짐작하지 않고 명령 결과에서 센다(Silo: 통합 15건을 "18개"로 적었다).
   조사·설계만 하고 끝난 작업은 cancel이 아니라 `done ID --close`로 닫는다(취소로 닫으면 지표에 취소로 남는다).
4. `docs/asterbraid/reports/YYYY-MM-DD-HHMM-<주제>.md`에 보고를 쓴다: 작업별 결과, 통합 커밋, 보류·남은 결정과 이유, 자리 비움 중 자동으로 정한 것, 하네스 문제, 지표를 최소 요약으로 남기며 원문이나 전체 테스트 로그를 복제하지 않는다. 끝 보고와 정리 작업을 새 구현 작업으로 다시 등록하지 않는다. 요구 문서 상태·INDEX를 고치고 그 파일들만 경로로 커밋한다.
   `docs/asterbraid/INDEX.md` 맨 위 `## 남은 일` 표(남은 일 | 종류 | 출처)를 고친다. 남은 일은 여기 한 곳에 모은다(Silo: 보고서·노트·외부 문서에 흩어졌다).
   - 넣는다: 후속 작업 후보, 사용자가 할 일, 다음 회차에 정할 결정·승인, 아직 등록하지 않은 로드맵 항목(프로젝트 문서의 할 일 목록은 가리킨다). 출처는 파일과 절.
   - 지운다: 작업으로 등록했거나 끝난 것. 옛 보고의 남은 일은 옮긴 뒤 그 보고의 INDEX 상태를 `대체됨`으로 바꾼다. 고친 뒤 `sched snapshot`(관제 화면 8 남은 일 탭이 읽는다).
5. 대화에 보고 요약과 "사용자가 할 일"(답할 결정, `main` 반영 등)을 적는다. push·`main` 반영은 하지 않는다.
   `main` 반영은 사용자가 직접 `uv run --no-project --offline python .claude/hooks/finalize.py --target <브랜치>`(미리보기, 이어서 `--apply`)로 하도록 안내한다.
   안내하기 전에 `git branch --list`·`git remote`로 대상 브랜치·원격이 실제로 있는지 보고, 없는 브랜치·원격에 대한 명령을 쓰지 않는다(e2e9).
6. 보고와 검증 메모에 "100%", "완벽", "원천 차단" 같은 절대 표현을 쓰지 않는다. 실제로 한 검사 범위(건수·조건·환경)로 적는다(e2e9).

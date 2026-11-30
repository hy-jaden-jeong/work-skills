#!/usr/bin/env bash
# 사람이 끼는 재현 loop.
# 이 파일을 복사해 아래 단계를 고친 뒤 돌린다.
# agent가 script를 돌리고, 사용자는 자기 터미널에서 안내를 따라 한다.
#
# 사용법:
#   bash hitl-loop.template.sh
#
# 도우미 두 개:
#   step "<안내>"            → 안내를 보이고 Enter를 기다린다
#   capture VAR "<질문>"     → 질문을 보이고 답을 VAR에 받는다
#
# 끝에서 받은 값을 KEY=VALUE로 찍는다. agent가 이 줄을 읽는다.
#
# capture한 값은 터미널에 다시 찍혀 agent가 읽는다. 그래서 capture로는 관찰한 것만 받고,
# 로그인은 step으로 사용자에게 맡긴다.
#
# mattpocock/skills의 diagnosing-bugs/scripts/hitl-loop.template.sh를 옮겨 고쳤다.
# Copyright (c) 2026 Matt Pocock. MIT License (https://github.com/mattpocock/skills/blob/main/LICENSE).

set -euo pipefail

step() {
  printf '\n>>> %s\n' "$1"
  read -r -p "    [다 했으면 Enter] " _
}

capture() {
  local var="$1" question="$2" answer
  printf '\n>>> %s\n' "$question"
  read -r -p "    > " answer
  printf -v "$var" '%s' "$answer"
}

# --- 여기부터 고친다 (아래는 가상 예시) -----------------------------------

step "http://localhost:3000 에서 앱을 열고 로그인한다."

capture ERRORED "주문 목록에서 '내보내기' 버튼을 누른다. 에러가 났나? (y/n)"

capture ERROR_MSG "에러 메시지를 붙여 넣는다 (없으면 'none'):"

# --- 여기까지 고친다 -----------------------------------------------------

printf '\n--- 받은 값 ---\n'
printf 'ERRORED=%s\n' "$ERRORED"
printf 'ERROR_MSG=%s\n' "$ERROR_MSG"

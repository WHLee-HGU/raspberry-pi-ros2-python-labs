#!/usr/bin/env bash
# Raspberry Pi 바탕화면에서 bash start.sh 로 실행합니다.
set -u
cd -- "$(dirname -- "$0")" || exit 1
show_help() {
    printf '%s\n' '교사용 영상처리 실습 메뉴' '사용: bash ~/pi_basics_6h/teacher_vision/start.sh' \
      '1 글자 읽기 / 2 장면 변화 / 3 종이 도형 / 4 준비 신호 / 5 경계 찾기' \
      '연습 예시와 실물 카메라 중 선택합니다. 실행 중 영상 창에서 q로 닫습니다.'
}
if [[ "${1:-}" == '--help' || "${1:-}" == '-h' ]]; then show_help; exit 0; fi
if (( $# )); then show_help; exit 2; fi
while true; do
    printf '\n어떤 활동을 할까요?\n  1 글자 읽기    2 장면 변화    3 종이 도형    4 준비 신호    5 경계 찾기    0 종료\n'
    read -r -p '번호를 입력하고 Enter를 누르세요: ' choice || exit 0
    case "$choice" in
        1) program=ocr.py ;; 2) program=motion.py ;; 3) program=shapes.py ;; 4) program=teacher_ready.py ;; 5) program=edges.py ;;
        0|q|Q) exit 0 ;;
        *) echo '0부터 5 중에서 선택하세요.'; continue ;;
    esac
    read -r -p '1 예시 자료 / 2 실제 카메라 / 0 이전 메뉴: ' mode || exit 0
    case "$mode" in
        1) if [[ "$choice" == 4 ]]; then args=(--source teacher_sample.avi); else args=(--demo); fi ;;
        2) if [[ "$choice" == 4 ]]; then args=(); else args=(--camera); fi ;;
        0) continue ;;
        *) echo '1 또는 2로 입력하면 활동이 시작됩니다.'; continue ;;
    esac
    if ! /usr/bin/python3 "$program" "${args[@]}"; then
        echo '위 오류를 확인하세요. 메뉴에서 예시 자료로 다시 실행해 볼 수 있습니다.'
    fi
done

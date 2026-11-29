#!/usr/bin/env bash
# 교사 연수용. Raspberry Pi OS 일반 사용자 터미널에서 실행합니다.
set -euo pipefail
if [[ "$(id -u)" == 0 ]]; then
    echo '일반 사용자 터미널에서 sudo 없이 bash로 설치 파일을 실행하세요.' >&2
    exit 1
fi
workspace="$(mktemp -d)"
trap 'rm -rf -- "$workspace"' EXIT
base='https://raw.githubusercontent.com/WHLee-HGU/raspberry-pi-ros2-python-labs/main/teacher-vision'
echo '1/3 교사 연수 예제 다운로드'
curl --fail --location --silent --show-error --retry 3 "$base/downloads/teacher-vision-26dc6c8c74daa232.zip" -o "$workspace/class.zip"
printf '%s  %s\n' '26dc6c8c74daa232bc09aeac6eebdd5451e4d871e7655b5955328cc66546061d' "$workspace/class.zip" | sha256sum -c -
/usr/bin/python3 -m zipfile -e "$workspace/class.zip" "$workspace/unpacked"
echo '2/3 OpenCV와 한글·영어 OCR 확인'
missing=()
for package in python3-opencv python3-numpy python3-picamera2 tesseract-ocr tesseract-ocr-kor tesseract-ocr-eng; do
    if [[ "$(dpkg-query -W -f='${Status}' "$package" 2>/dev/null || true)" != 'install ok installed' ]]; then
        missing+=("$package")
    fi
done
if ((${#missing[@]})); then
    sudo apt-get update
    sudo apt-get install -y --no-install-recommends "${missing[@]}"
fi
echo '3/3 실습 파일 설치'
/usr/bin/python3 "$workspace/unpacked/install_files.py" "$workspace/unpacked" "$HOME/pi_basics_6h"
echo '완료. 파이 바탕화면 터미널에서 아래 명령으로 활동 메뉴를 엽니다.'
printf '%s\n' 'bash ~/pi_basics_6h/teacher_vision/start.sh'

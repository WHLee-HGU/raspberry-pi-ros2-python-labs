#!/usr/bin/env bash
set -euo pipefail
target="$HOME/camera-day2"
if [[ -e "$target" ]]; then
    echo "기존 폴더를 보관합니다. 실행: bash ~/camera-day2/start.sh"
    exit 0
fi
scratch=$(mktemp -d "$HOME/.camera-day2-XXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
curl -fLsS --retry 2 https://raw.githubusercontent.com/WHLee-HGU/raspberry-pi-ros2-python-labs/main/teacher-vision/day2/camera-day2.zip -o "$scratch/kit.zip"
echo "edbf0c157794071f258ea8c9983f4e9df585699e840622b2466ba05f718c7eea  $scratch/kit.zip" | sha256sum -c -
/usr/bin/python3 -m zipfile -e "$scratch/kit.zip" "$scratch/unpacked"
mv -nT -- "$scratch/unpacked/camera-day2" "$target"
echo "실습 메뉴: bash ~/camera-day2/start.sh"

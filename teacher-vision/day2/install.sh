#!/usr/bin/env bash
set -euo pipefail
case "${1:-}" in ""|--files-only) ;; *) echo "사용법: bash install.sh [--files-only]"; exit 2;; esac
target="$HOME/camera-day2"
digest=06edffa5dfca82a932aa5b3bc934dae9374037d0a10468cd60b929293f021378
exec 9>"$HOME/.camera-day2-install.lock"
flock 9
if [[ -f "$target/.bundle-sha256" && "$(cat "$target/.bundle-sha256")" == "$digest" && -f "$target/setup.sh" && -f "$target/start.sh" ]]; then
  if [[ ${1:-} != --files-only ]]; then bash "$target/setup.sh"; fi
  echo '준비 완료. 실행: bash ~/camera-day2/start.sh'
  exit 0
fi
scratch=$(mktemp -d "$HOME/.camera-day2-XXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
curl -fLsS --retry 3 "https://raw.githubusercontent.com/WHLee-HGU/raspberry-pi-ros2-python-labs/main/teacher-vision/day2/camera-day2.zip?version=$digest" -o "$scratch/kit.zip"
echo "$digest  $scratch/kit.zip" | sha256sum -c -
/usr/bin/python3 -m zipfile -e "$scratch/kit.zip" "$scratch/unpacked"
fresh="$scratch/unpacked/camera-day2"
if [[ ${1:-} != --files-only ]]; then bash "$fresh/setup.sh"; fi
printf '%s\n' "$digest" > "$fresh/.bundle-sha256"
if [[ -e "$target" || -L "$target" ]]; then
  backup=$(mktemp -d "$HOME/camera-day2-backup-XXXXXX")
  mv -T -- "$target" "$backup/camera-day2"
  if ! mv -T -- "$fresh" "$target"; then mv -T -- "$backup/camera-day2" "$target"; exit 1; fi
  echo "이전 폴더 보관: $backup/camera-day2"
else
  mv -T -- "$fresh" "$target"
fi
echo '준비 완료. 실행: bash ~/camera-day2/start.sh'

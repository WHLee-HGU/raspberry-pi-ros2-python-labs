# 교사 연수 2일차 · 카메라 한 대로 공간과 물체 기록하기

[교사용 PowerPoint 내려받기](https://raw.githubusercontent.com/WHLee-HGU/raspberry-pi-ros2-python-labs/main/teacher-vision/day2/camera-day2.pptx) · [실습 ZIP 받기](https://raw.githubusercontent.com/WHLee-HGU/raspberry-pi-ros2-python-labs/main/teacher-vision/day2/camera-day2.zip)

노트북에서는 ZIP을 풀고 `camera-day2/viewer/index.html`을 브라우저로 여세요. ‘교실 한 바퀴’와 ‘상자 3D’를 번갈아 골라 마우스로 드래그하고 휠로 확대해 보세요. 예시와 뷰어는 오프라인에서도 열립니다. 인쇄하거나 함께 읽을 설명은 같은 폴더의 `수업안내.txt`에 있습니다.

## 라즈베리파이에서 시작하기

수업용 Bookworm 64비트 Desktop의 터미널에 아래 두 줄을 차례로 입력합니다. 자료를 내려받아 검증하고 `~/camera-day2`에 풉니다. 기존 수업 폴더와 별도로 설치됩니다.

```bash
curl -fL https://raw.githubusercontent.com/WHLee-HGU/raspberry-pi-ros2-python-labs/main/teacher-vision/day2/install.sh -o /tmp/camera-day2-install.sh
bash /tmp/camera-day2-install.sh
```

수업을 시작할 때 아래 명령을 입력하세요.

```bash
bash ~/camera-day2/start.sh
```

| 메뉴 | 할 일 | 확인 방법 |
| --- | --- | --- |
| 1 | 완성된 예시 둘러보기 | 파노라마를 한 바퀴 돌고 상자의 옆면을 봅니다. |
| 2 | 약 380° 촬영 후 수평 360° 파노라마 합성 | 렌즈 위치를 유지하고 오른쪽으로 15~20°씩 돌며 Space로 저장합니다. 첫 장면을 20° 지나 q로 마칩니다. 생성된 JPG를 뷰어에서 엽니다. |
| 3 | 책상 위 물체의 사진 수집 | 무늬가 있는 무광 상자는 고정하고 카메라가 돕니다. 높이를 바꿔 두 바퀴, 36~48장을 찍습니다. |
| 4 | 동봉 사진으로 파노라마 다시 합성 | 현장에서 촬영이 어려우면 같은 합성 과정을 예시 사진으로 실행합니다. |

선택 실습에서는 Bookworm의 COLMAP 3.8을 미리 설치한 장비에서 아래 두 줄로 사진을 3D 색 점으로 복원합니다. 각 조가 촬영한 사진으로 바꾸려면 두 번째 줄의 `object_demo` 자리에 메뉴 3에서 출력된 사진 폴더의 경로를 넣습니다. 마치면 뷰어의 ‘내 3D 점’에서 결과 경로의 `points3D.txt`를 여세요.

```bash
cd ~/camera-day2
bash reconstruct.sh object_demo
```

## 강사 사전 점검

1. `rpicam-hello --list-cameras`에서 센서와 목록 번호를 확인합니다. 첫 센서라면 `rpicam-hello --camera 0 -t 5000`으로 실제 영상도 확인합니다.
2. `/usr/bin/python3 -c "import cv2; from picamera2 import Picamera2; print(cv2.__version__)"`으로 패키지를 점검합니다. 누락된 경우 `sudo apt update` 후 `sudo apt install python3-opencv python3-picamera2`를 사용합니다. 새로 카드를 만들 때만 별도의 빈 microSD를 씁니다.
3. 현장 3D 복원을 할 장비는 `sudo apt install colmap`으로 준비하고 같은 장비에서 미리 시간을 재세요. 기본 활동은 모든 조의 물체 촬영과 동봉 결과 관찰입니다.
4. 개인 노트북의 Codex에서 ZIP을 푼 폴더를 열고 `capture.py`를 읽게 합니다. 목표 20장 중 현재 몇 장인지 미리보기에 표시하는 수정본을 만들어 원본 사진, 카운트, 종료 후 재실행을 시험합니다.

예시 파노라마의 원본 20장과 예시 상자의 원본 40장은 합성 이미지입니다. 상자 사진으로 노트북에서 40개 시점과 4,372개의 색 점을 실제 복원했습니다. 실물 결과와 소요 시간은 촬영 조건과 하드웨어에 따라 달라집니다.

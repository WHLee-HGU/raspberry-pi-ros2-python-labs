# 교사 연수 영상처리 실습

[교사 연수 2일차 · Codex, 380° 파노라마 촬영, 책상 위 물체 3D 복원](day2/)

[교사용 PowerPoint 교재 다운로드](https://raw.githubusercontent.com/WHLee-HGU/raspberry-pi-ros2-python-labs/main/teacher-vision/materials/teacher-vision.pptx)

수업용 Raspberry Pi OS Bookworm 카드를 넣은 라즈베리파이에서 실행합니다. 모니터·키보드·마우스를 연결하고 바탕화면에서 터미널을 엽니다. 글자 읽기, 장면 변화, 도형, 초록 카드 준비 신호, 경계 찾기는 카메라 없이 예시 자료로도 시험할 수 있습니다.

## 처음 한 번 설치하기

파이를 인터넷에 연결하고 아래 두 줄을 차례로 붙여 넣으세요. 첫 줄은 설치 파일을 내려받고, 둘째 줄은 예제와 빠진 한글·영어 글자 인식 패키지를 설치합니다. 패키지 설치 중 비밀번호를 묻는다면 해당 파이 로그인 비밀번호를 입력합니다.

```bash
curl -fL https://raw.githubusercontent.com/WHLee-HGU/raspberry-pi-ros2-python-labs/main/teacher-vision/install.sh -o /tmp/teacher-vision-install.sh
bash /tmp/teacher-vision-install.sh
```

새 예제는 `~/pi_basics_6h/teacher_vision`에 들어갑니다. 새 버전이 나오면 같은 명령을 다시 사용하세요. 설치기는 원래의 `vision`에 없는 예제만 추가합니다. `teacher_vision`의 배포 파일을 직접 수정했다면 재설치 시 다른 내용이 있는 파일을 `~/pi_basics_6h/teacher_vision_backups`에 보관합니다.

모둠에서는 아래 한 줄로 시작하세요. 번호를 선택한 뒤 **1 예시 자료** 또는 **2 실제 카메라**를 선택합니다.

```bash
bash ~/pi_basics_6h/teacher_vision/start.sh
```

## 예시부터 실행하기

```bash
cd ~/pi_basics_6h/teacher_vision
```

시작할 활동을 골라 아래 명령 하나를 입력합니다.

| 활동 | 실행 명령 | 관찰할 것 |
| --- | --- | --- |
| 한글·영어 표지 읽기 | `/usr/bin/python3 ocr.py --demo` | 터미널에서 원본 표지의 글자와 인식 결과를 대조합니다. 이미지는 `assets/ocr_sign.png`입니다. |
| 책상 장면 변화 | `/usr/bin/python3 motion.py --demo` | 기준 장면과 달라진 픽셀을 봅니다. 실제 카메라에서 b로 기준을 새로 정할 수 있습니다. |
| 종이 도형 분류 | `/usr/bin/python3 shapes.py --demo` | Space로 다음 장면을 보며 도형이 붙을 때 결과를 비교합니다. |
| 준비 신호 | `/usr/bin/python3 teacher_ready.py --source teacher_sample.avi` | 초록 물체가 1초 동안 유지될 때 READY가 뜹니다. 끝에 `--roi`를 더해 중앙 구역만 비교하세요. |
| 경계 찾기 | `/usr/bin/python3 edges.py --demo` | 왼쪽 원본과 오른쪽 경계 영상을 비교합니다. 밝기가 급하게 바뀌는 곳이 흰 선으로 나타납니다. |

글자·장면 변화·도형·경계 찾기에서 실제 카메라를 사용할 때는 `--demo`를 `--camera`로 바꿉니다. 글자는 미리보기 창에서 Space를 눌러 읽고 터미널에서 결과를 봅니다. 도형은 밝은 바탕에 어두운 도형을 분리해 놓습니다. 창을 선택하고 q로 종료한 뒤 다음 활동으로 넘어갑니다.

**경계 찾기 실험**은 메뉴에서 **5 → 2**를 선택합니다. 책 표지를 비추고 책의 가장자리, 인쇄한 글자, 그림자 중에서 어느 부분이 흰 선으로 남는지 살펴보세요. 영상 창에서 `[`를 누르면 검출 기준이 낮아져 옅은 경계까지 나타납니다. `]`를 누르면 기준이 높아져 강한 경계가 남습니다. `q`로 메뉴에 돌아갑니다.

## 기존 수업용 카드에서 손과 사물을 인식하기

```bash
cd ~/pi_basics_6h
.venv-mp/bin/python vision/mediapipe_landmarks.py --mode hands
```

전신은 마지막 `hands`를 `pose`로 바꿉니다. 사물 검출은 같은 폴더에서 `.venv-yolo/bin/python vision/yolo_camera.py --conf 0.40`으로 실행합니다. 이 두 실습은 수업용 SD 카드의 가상환경과 모델을 사용합니다. 손·전신 모델이 없으면 인터넷이 될 때 해당 명령 끝에 `--prepare-models`를 붙여 먼저 준비하세요. YOLO 모델이 없으면 `.venv-yolo/bin/python vision/prepare_models.py yolo`로 준비합니다.

## AI와 파일 바꾸기

[노트북용 프로젝트 ZIP](https://raw.githubusercontent.com/WHLee-HGU/raspberry-pi-ros2-python-labs/main/teacher-vision/downloads/teacher-project.zip)을 풀고 `starter` 폴더를 Codex 또는 Claude Code로 엽니다. AI에 `vision/opencv_color.py`를 읽게 하고 새 파일 `vision/teacher_ready.py`를 만들도록 요청한 뒤 결과를 파이에 복사해 비교합니다. 강사용 완성본은 `reference/teacher_ready.py`입니다. 실제 카메라 없이 실험할 때는 ZIP의 `pi_files/teacher_sample.avi`를 사용하세요.

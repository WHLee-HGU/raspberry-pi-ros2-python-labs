"""움직임·도형 실험에서 함께 쓰는 CSI 입력과 화면 표시."""
import argparse
from contextlib import contextmanager
import cv2


def options(title, camera_frames):
    parser = argparse.ArgumentParser(description=title)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--demo', action='store_true', help='준비된 예시로 실행 (기본)')
    choice.add_argument('--camera', action='store_true', help='파이 CSI 카메라 사용')
    parser.add_argument('--headless', action='store_true', help='창 없이 결과를 터미널에 출력')
    parser.add_argument('--frames', type=int, help='처리할 최대 프레임 수')
    args = parser.parse_args()
    if args.frames is not None and args.frames < 1:
        parser.error('--frames 값은 1 이상이어야 합니다.')
    if args.camera and args.headless and args.frames is None:
        args.frames = camera_frames
    return args


@contextmanager
def csi_camera():
    from picamera2 import Picamera2
    from libcamera import controls
    # 앞선 수업의 카메라 예제와 같은 640x480 OpenCV BGR 배열을 받는다.
    camera = Picamera2()
    try:
        config = camera.create_video_configuration(main={'size': (640, 480), 'format': 'RGB888'})
        camera.configure(config)
        if 'AfMode' in camera.camera_controls:
            camera.set_controls({'AfMode': controls.AfModeEnum.Continuous})
        camera.start()
        try:
            yield camera
        finally:
            camera.stop()
    finally:
        camera.close()


def side_by_side(frame, mask):
    # 기본 크기는 두 창을 나란히 놓을 필요 없이 960픽셀 화면 하나에 맞춘다.
    import numpy as np
    left = cv2.resize(frame, (480, 360), interpolation=cv2.INTER_AREA)
    right = cv2.resize(mask, (480, 360), interpolation=cv2.INTER_NEAREST)
    return np.hstack((left, cv2.cvtColor(right, cv2.COLOR_GRAY2BGR)))


def legend(frame, text, y=30):
    cv2.putText(frame, text, (10, y), cv2.FONT_HERSHEY_SIMPLEX, .69, (0, 0, 0), 4, cv2.LINE_AA)
    cv2.putText(frame, text, (10, y), cv2.FONT_HERSHEY_SIMPLEX, .69, (255, 255, 255), 1, cv2.LINE_AA)

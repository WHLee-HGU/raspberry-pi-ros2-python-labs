"""초록 물체를 1초 연속 비추면 READY를 표시합니다. q 키로 종료합니다."""
import argparse
import math
from pathlib import Path
import time

import cv2


def find_green(frame, central_only):
    """초록색 마스크와 면적이 300픽셀²를 넘는 가장 큰 윤곽의 상자를 반환합니다."""
    hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (35, 70, 50), (85, 255, 255))
    region = None
    if central_only:
        height, width = mask.shape
        left, right = width // 4, 3 * width // 4
        top, bottom = height // 4, 3 * height // 4
        mask[:top, :] = 0
        mask[bottom:, :] = 0
        mask[:, :left] = 0
        mask[:, right:] = 0
        region = (left, top, right - 1, bottom - 1)
    contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    box = None
    if contours:
        largest = max(contours, key=cv2.contourArea)
        if cv2.contourArea(largest) > 300:
            box = cv2.boundingRect(largest)
    return mask, box, region


def ready_signal(detected, first_seen, now):
    """검출이 끊긴 프레임에서 타이머도 즉시 초기화합니다."""
    if not detected:
        return None, 'WAIT'
    if first_seen is None:
        first_seen = now
    return first_seen, 'READY' if now - first_seen >= 1.0 else 'WAIT'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--roi', action='store_true', help='화면의 중앙 사각형에서만 검출')
    parser.add_argument('--source', default='picamera2',
                        help='picamera2, USB 카메라 번호, 또는 동영상 파일 경로')
    args = parser.parse_args()
    from camera_source import FrameSource
    source = FrameSource(args.source)
    first_seen = None
    try:
        if not source.isOpened():
            raise SystemExit('영상 입력을 열 수 없습니다. 카메라 연결 또는 파일 경로를 확인하세요.')
        file_fps = None
        if args.source != 'picamera2' and not args.source.isdecimal() and Path(args.source).is_file():
            file_fps = source.cap.get(cv2.CAP_PROP_FPS)
            if not math.isfinite(file_fps) or file_fps <= 0:
                raise SystemExit('이 동영상의 초당 프레임 수를 확인할 수 없습니다.')
        source.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        source.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        names = ('Ready signal', 'HSV mask')
        for x, name in zip((30, 620), names):
            cv2.namedWindow(name, cv2.WINDOW_NORMAL)
            cv2.resizeWindow(name, 560, 420)
            cv2.moveWindow(name, x, 70)
        frame_number = 0
        while True:
            ok, frame = source.read()
            if not ok:
                break
            # 녹화 파일은 촬영 당시의 시간, 실시간 입력은 실제 경과 시간을 사용합니다.
            now = frame_number / file_fps if file_fps else time.monotonic()
            frame_number += 1
            mask, box, region = find_green(frame, args.roi)
            first_seen, status = ready_signal(box is not None, first_seen, now)
            if region is not None:
                x1, y1, x2, y2 = region
                cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 180, 0), 2)
            if box is not None:
                x, y, w, h = box
                cv2.rectangle(frame, (x, y), (x + w - 1, y + h - 1), (0, 255, 0), 2)
            cv2.rectangle(frame, (0, 0), (160, 46), (25, 25, 25), -1)
            cv2.putText(frame, status, (10, 34), cv2.FONT_HERSHEY_SIMPLEX,
                        1, (40, 240, 100) if status == 'READY' else (255, 255, 255), 2)
            cv2.imshow(names[0], frame)
            cv2.imshow(names[1], mask)
            delay = max(1, round(1000 / file_fps)) if file_fps else 1
            if cv2.waitKey(delay) & 0xff in (ord('q'), ord('Q'), 27):
                break
    finally:
        source.release()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()

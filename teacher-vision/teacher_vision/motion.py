"""빈 책상의 기준 영상과 현재 영상을 비교합니다. b: 기준 갱신, q: 종료."""
from contextlib import nullcontext
import cv2
import numpy as np
from classroom_cv import csi_camera, legend, options, side_by_side


def demo_frame(index):
    """10 fps, 6초. 빈 책상 → 움직이는 물체 → 정지한 물체 → 빈 책상."""
    frame = np.full((480, 640, 3), (186, 194, 198), np.uint8)
    if 10 <= index < 45:
        left = 60 + min(index - 10, 15) * 17
        cv2.rectangle(frame, (left, 175), (left + 122, 265), (45, 46, 61), -1)
    return frame


def blurred_gray(frame):
    return cv2.GaussianBlur(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY), (7, 7), 0)


def compare(reference, current):
    diff = cv2.absdiff(reference, current)
    _, mask = cv2.threshold(diff, 32, 255, cv2.THRESH_BINARY)
    mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
    outlines, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = [cv2.boundingRect(c) for c in outlines if cv2.contourArea(c) >= 500]
    percent = 100.0 * cv2.countNonZero(mask) / mask.size
    return mask, boxes, percent


def main():
    args = options(__doc__, 60)
    limit = args.frames if args.camera else min(args.frames or 60, 60)
    ref = last_state = None
    index = 0
    changes = 0
    if args.camera:
        print('카메라를 고정하고 빈 책상을 보여 주세요. 노출이 안정되면 b로 기준을 갱신합니다.', flush=True)
    try:
        with (csi_camera() if args.camera else nullcontext()) as camera:
            while limit is None or index < limit:
                frame = camera.capture_array('main') if args.camera else demo_frame(index)
                gray = blurred_gray(frame)
                if ref is None:
                    ref = gray
                mask, boxes, percent = compare(ref, gray)
                state = 'CHANGE' if boxes else 'CLEAR'
                changes += bool(boxes)
                if state != last_state:
                    print(f'frame={index:03d} state={state} changed_pixels={percent:.1f}%', flush=True)
                    last_state = state
                index += 1
                if args.headless:
                    continue
                for x, y, w, h in boxes:
                    cv2.rectangle(frame, (x, y), (x+w-1, y+h-1), (0, 200, 255), 3)
                legend(frame, f'{state}   {percent:.1f}% changed')
                legend(frame, 'b: new background   q: quit', 60)
                cv2.imshow('Desk change  |  camera + difference mask', side_by_side(frame, mask))
                key = cv2.waitKey(1 if args.camera else 100) & 0xff
                if key in (ord('q'), ord('Q'), 27):
                    break
                if key in (ord('b'), ord('B')):
                    ref = gray
                    print('기준 영상을 현재 장면으로 바꿨습니다.', flush=True)
    except KeyboardInterrupt:
        pass
    finally:
        if not args.headless:
            cv2.destroyAllWindows()
    print(f'frames={index} change_frames={changes}')


if __name__ == '__main__':
    main()

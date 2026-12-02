"""카메라나 움직이는 예시에서 밝기가 급격히 바뀌는 경계를 찾습니다."""
from contextlib import nullcontext
from time import monotonic

import cv2
import numpy as np

from classroom_cv import csi_camera, options, side_by_side


WINDOW = "Edges - Original | Canny"


def demo_frame(index):
    """진한 테두리와 연한 줄이 있는 종이, 옆으로 움직이는 공을 만듭니다."""
    frame = np.full((480, 640, 3), 220, dtype=np.uint8)
    cv2.rectangle(frame, (66, 80), (334, 370), (245, 245, 245), -1)
    cv2.rectangle(frame, (66, 80), (334, 370), (50, 50, 50), 3)
    for row, shade in enumerate((100, 160, 190, 205, 220, 230)):
        y = 132 + 36 * row
        cv2.line(frame, (110, y), (282, y), (shade, shade, shade), 5)
    x = 420 + abs(index % 120 - 60) * 2
    cv2.circle(frame, (x, 235), 52, (110, 65, 45), -1)
    return frame


def find_edges(frame, low):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    smooth = cv2.GaussianBlur(gray, (5, 5), 0)
    # 높은 기준을 넘은 경계와, 거기에 이어지는 약한 경계를 남깁니다.
    return cv2.Canny(smooth, low, 2 * low, L2gradient=True)


def main():
    args = options(__doc__, 60)
    limit = args.frames
    if args.headless and limit is None:
        limit = 60
    low = 50
    frames = 0
    next_report = 0
    print("왼쪽은 원본, 오른쪽 흰 선은 경계입니다. [ 더 민감하게 / ] 덜 민감하게 / q 종료", flush=True)
    try:
        with (csi_camera() if args.camera else nullcontext()) as camera:
            if not args.headless:
                cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
                cv2.resizeWindow(WINDOW, 960, 404)
            while limit is None or frames < limit:
                frame = camera.capture_array("main") if args.camera else demo_frame(frames)
                edges = find_edges(frame, low)
                frames += 1
                now = monotonic()
                if now >= next_report:
                    print(f"frames={frames} edge_pixels={cv2.countNonZero(edges)}", flush=True)
                    next_report = now + 5
                if args.headless:
                    continue
                panels = side_by_side(frame, edges)
                view = cv2.copyMakeBorder(panels, 38, 0, 0, 0, cv2.BORDER_CONSTANT)
                cv2.putText(view, "Original", (12, 26), cv2.FONT_HERSHEY_SIMPLEX,
                            0.7, (255, 255, 255), 1, cv2.LINE_AA)
                cv2.putText(view, f"Canny {low}/{2*low}   [ more   ] less   Q quit",
                            (490, 26), cv2.FONT_HERSHEY_SIMPLEX, 0.58,
                            (255, 255, 255), 1, cv2.LINE_AA)
                cv2.imshow(WINDOW, view)
                key = cv2.waitKey(1 if args.camera else 40) & 0xff
                if key in (ord("q"), ord("Q"), 27):
                    break
                if key == ord("["):
                    low = max(5, low - 10)
                elif key == ord("]"):
                    low = min(150, low + 10)
                if cv2.getWindowProperty(WINDOW, cv2.WND_PROP_VISIBLE) == 0:
                    break
    except KeyboardInterrupt:
        pass
    finally:
        if not args.headless:
            cv2.destroyAllWindows()
    print(f"frames={frames} 종료", flush=True)


if __name__ == "__main__":
    main()

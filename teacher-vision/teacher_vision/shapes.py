"""밝은 바탕 위의 진한 평면 도형을 찾습니다. 데모: 스페이스로 다음 장면, q로 종료."""
from collections import Counter
from contextlib import nullcontext
import cv2
import numpy as np
from classroom_cv import csi_camera, legend, options, side_by_side


def demo_frame(scene):
    frame = np.full((480, 640, 3), 247, np.uint8)
    ink = (32, 35, 39)
    triangle = np.array([(62, 224), (125, 117), (188, 224)], np.int32)
    cv2.fillPoly(frame, [triangle], ink)
    # 두 번째 장면에서는 정사각형을 원에 접촉시켜 한 윤곽으로 합친다.
    left = (242, 394, 242)[scene]
    cv2.rectangle(frame, (left, 132), (left+94, 226), ink, -1)
    cv2.circle(frame, (483, 180), 58, ink, -1)
    cv2.rectangle(frame, (185, 313), (365, 365), ink, -1)
    if scene == 2:
        cv2.rectangle(frame, (474, 104), (549, 256), (247, 247, 247), -1)
    return frame


def classify(contour):
    perimeter = cv2.arcLength(contour, True)
    area = cv2.contourArea(contour)
    vertices = cv2.approxPolyDP(contour, .022 * perimeter, True)
    if len(vertices) == 3:
        return 'triangle'
    if len(vertices) == 4:
        # 기울어진 직사각형도 같은 종류로 분류한다.
        _, (w, h), _ = cv2.minAreaRect(vertices)
        if min(w, h) <= 0 or area / (w*h) < .87:
            return 'other'
        return 'square' if min(w, h) / max(w, h) >= .88 else 'rectangle'
    if len(vertices) >= 6:
        _, (w, h), _ = cv2.minAreaRect(contour)
        circularity = 4 * np.pi * area / perimeter**2
        if circularity > .80 and min(w, h) / max(w, h) > .86:
            return 'circle'
    return 'other'


def find_shapes(frame):
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    blurred = cv2.GaussianBlur(gray, (5, 5), 0)
    _, mask = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV | cv2.THRESH_OTSU)
    outlines, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    h, w = mask.shape
    found = []
    for contour in outlines:
        x, y, width, height = cv2.boundingRect(contour)
        if cv2.contourArea(contour) < 600 or x <= 1 or y <= 1 or x+width >= w-1 or y+height >= h-1:
            continue
        found.append((classify(contour), contour, x, y))
    return mask, found


def main():
    args = options(__doc__, 30)
    # 창 없는 데모는 장면을 각각 한 번 판정하고, 창에서는 키를 기다린다.
    index = 0
    scene = 0
    try:
        with (csi_camera() if args.camera else nullcontext()) as camera:
            while args.frames is None or index < args.frames:
                frame = camera.capture_array('main') if args.camera else demo_frame(scene)
                mask, found = find_shapes(frame)
                count = Counter(name for name, *_ in found)
                index += 1
                if not args.camera or index == 1:
                    label = 'camera' if args.camera else ('separate', 'touching', 'occluded')[scene]
                    print(f'{label}: {dict(sorted(count.items()))}  objects={len(found)}', flush=True)
                if not args.headless:
                    for name, contour, x, y in found:
                        cv2.drawContours(frame, [contour], -1, (0, 150, 210), 3)
                        cv2.putText(frame, name, (x, max(y - 8, 18)), cv2.FONT_HERSHEY_SIMPLEX,
                                    .61, (140, 65, 0), 2, cv2.LINE_AA)
                    legend(frame, f'Objects: {len(found)}   q: quit')
                    if not args.camera:
                        legend(frame, f'Scene {scene+1}/3   Space: next', 58)
                    cv2.imshow('Shapes  |  camera + silhouette', side_by_side(frame, mask))
                    key = cv2.waitKey(1 if args.camera else 0) & 0xff
                    if key in (ord('q'), ord('Q'), 27):
                        break
                    if not args.camera and key != ord(' '):
                        continue
                if not args.camera:
                    scene += 1
                    if scene == 3:
                        break
    except KeyboardInterrupt:
        pass
    finally:
        if not args.headless:
            cv2.destroyAllWindows()


if __name__ == '__main__':
    main()

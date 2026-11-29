"""한글·영문 표지판을 읽는 글자 인식 실습. 결과는 터미널에 표시합니다."""
import argparse
from pathlib import Path
import shutil
import subprocess


SAMPLE = Path(__file__).resolve().parent / "assets" / "ocr_sign.png"


def recognize(executable, image_bytes, language):
    """이미지를 메모리로 전달하고 Tesseract가 읽은 문장을 반환합니다."""
    try:
        result = subprocess.run(
            [executable, "stdin", "stdout", "-l", language, "--psm", "6"],
            input=image_bytes, capture_output=True, timeout=30, check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise RuntimeError("30초 안에 읽지 못했습니다. 글자가 큰 표지로 다시 시도하세요.") from error
    if result.returncode:
        detail = result.stderr.decode("utf-8", errors="replace").strip()
        raise RuntimeError(f"OCR 오류: 언어 자료({language})와 이미지 형식을 확인하세요.\n{detail}")
    return result.stdout.decode("utf-8", errors="replace").strip()


def report(text):
    print("\n읽은 글자", flush=True)
    print(text or "(읽힌 글자가 없습니다. 글자를 크게 비추고 조명과 초점을 확인하세요.)", flush=True)


def camera_demo(executable, language):
    import cv2
    from camera_source import FrameSource

    source = FrameSource("picamera2")
    window = "OCR - Space: read / Q: quit"
    try:
        print("글자가 카메라를 정면으로 향하게 놓으세요. 영상 창에서 Space를 누르면 한 번 읽습니다.", flush=True)
        while True:
            ok, frame = source.read()
            if not ok:
                raise RuntimeError("카메라 영상을 읽지 못했습니다.")
            cv2.imshow(window, frame)
            key = cv2.waitKey(20) & 0xff
            if key in (ord("q"), ord("Q"), 27):
                break
            if key == ord(" "):
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
                ok, png = cv2.imencode(".png", gray)
                if not ok:
                    raise RuntimeError("이번 영상의 글자를 읽을 수 없습니다.")
                print("읽는 중…", flush=True)
                report(recognize(executable, png.tobytes(), language))
    finally:
        source.release()
        cv2.destroyAllWindows()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--demo", action="store_true", help="동봉된 표지 한 장 읽기 (기본 동작)")
    mode.add_argument("--image", type=Path, help="읽을 표지판 사진 (기본: 동봉된 표지)")
    mode.add_argument("--camera", action="store_true", help="파이 카메라로 읽기. Space로 인식, Q로 종료")
    parser.add_argument("--lang", default="kor+eng", help="Tesseract 인식 언어 (기본: kor+eng)")
    args = parser.parse_args()
    executable = shutil.which("tesseract")
    if not executable:
        raise SystemExit("Tesseract를 찾을 수 없습니다. 준비할 패키지: tesseract-ocr tesseract-ocr-kor tesseract-ocr-eng")
    try:
        if args.camera:
            camera_demo(executable, args.lang)
        else:
            image_path = args.image or SAMPLE
            report(recognize(executable, image_path.read_bytes(), args.lang))
    except (ImportError, OSError, RuntimeError) as error:
        raise SystemExit(str(error)) from error
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()

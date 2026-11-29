"""Install the teacher project, backing up edits to managed teacher files."""
import filecmp
import os
import shutil
import sys
import tempfile
from pathlib import Path

def install(source, root):
    root.mkdir(parents=True, exist_ok=True)
    root = root.resolve()
    backup = None

    def place(src, relative, missing_only=False):
        nonlocal backup
        dest = root / relative
        if not dest.resolve().is_relative_to(root) or dest.is_symlink():
            raise ValueError(f"설치 폴더 밖을 가리키는 경로를 확인해 주세요: {dest}")
        if dest.exists():
            if not dest.is_file():
                raise ValueError(f"파일을 설치할 위치에 폴더가 있습니다: {dest}")
            if missing_only or filecmp.cmp(src, dest, shallow=False):
                return
            if backup is None:
                parent = root / "teacher_vision_backups"
                parent.mkdir(exist_ok=True)
                if parent.is_symlink():
                    raise ValueError("백업 폴더 경로를 확인해 주세요.")
                backup = Path(tempfile.mkdtemp(prefix="before-update-", dir=parent))
            old = backup / relative
            old.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(dest, old)
        dest.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=dest.parent, delete=False) as temp:
            tmp = Path(temp.name)
        try:
            shutil.copyfile(src, tmp)
            tmp.chmod(0o644)
            os.replace(tmp, dest)
        finally:
            tmp.unlink(missing_ok=True)

    for src in sorted((source / "teacher_vision").rglob("*")):
        if src.is_file() and "__pycache__" not in src.parts:
            place(src, src.relative_to(source))
    for src in sorted((source / "base_vision").glob("*.py")):
        place(src, Path("vision") / src.name, missing_only=True)
    place(source / "teacher_vision" / "teacher_ready.py", Path("vision/teacher_ready.py"), missing_only=True)
    place(source / "teacher_vision" / "teacher_sample.avi", Path("teacher_sample.avi"), missing_only=True)
    print(f"실습 폴더: {root / 'teacher_vision'}")
    if backup:
        print(f"이전에 수정한 파일의 백업: {backup}")

if __name__ == "__main__":
    install(Path(sys.argv[1]), Path(sys.argv[2]))

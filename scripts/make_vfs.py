"""Собирает тестовые ZIP-архивы для VFS из папок data/ в out/vfs/.

Архивы и двоичные файлы в репозитории не хранятся. Двоичный файл лежит
в data/ в виде base64 с расширением .b64, при сборке он декодируется и
попадает в архив без этого расширения.
"""

import base64
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / "data"
TARGET = ROOT / "out" / "vfs"
BINARY_SUFFIX = ".b64"


def pack(folder: Path, target: Path) -> None:
    """Упаковывает папку в архив."""
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(folder.rglob("*")):
            name = path.relative_to(folder)
            if path.suffix == BINARY_SUFFIX:
                data = base64.b64decode(path.read_bytes())
                archive.writestr(name.with_suffix("").as_posix(), data)
            else:
                archive.write(path, name.as_posix())


def main() -> None:
    """Собирает по архиву из каждой папки data/."""
    TARGET.mkdir(parents=True, exist_ok=True)
    for folder in sorted(SOURCE.iterdir()):
        pack(folder, TARGET / f"{folder.name}.zip")


if __name__ == "__main__":
    main()

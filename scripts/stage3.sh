#!/bin/sh
# Этап 3: загрузка разных VFS и ошибки загрузки.
# Каждый запуск открывает окно, следующий начинается после его закрытия.
set -u
cd "$(dirname "$0")/.."

"${PYTHON:-python3}" scripts/make_vfs.py

show() {
    echo "=== --vfs $1 ==="
    ./run.sh run --vfs "$1" --script startup/stage3.txt
}

show out/vfs/minimal.zip
show out/vfs/files.zip
show out/vfs/deep.zip
show out/vfs/missing.zip
show README.md

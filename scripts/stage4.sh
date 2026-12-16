#!/bin/sh
# Этап 4: команды ls, cd, cat и uniq во всех режимах.
# Каждый запуск открывает окно, следующий начинается после его закрытия.
set -u
cd "$(dirname "$0")/.."

"${PYTHON:-python3}" scripts/make_vfs.py
./run.sh run --vfs out/vfs/deep.zip --script startup/stage4.txt
./run.sh run --vfs out/vfs/files.zip --script startup/stage4_files.txt

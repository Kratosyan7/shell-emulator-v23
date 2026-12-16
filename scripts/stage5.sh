#!/bin/sh
# Этап 5: удаление файлов и каталогов. Второй запуск с тем же архивом
# показывает, что на диске ничего не изменилось.
# Каждый запуск открывает окно, следующий начинается после его закрытия.
set -u
cd "$(dirname "$0")/.."

"${PYTHON:-python3}" scripts/make_vfs.py
./run.sh run --vfs out/vfs/deep.zip --log out/stage5.xml \
    --script startup/stage5.txt
./run.sh run --vfs out/vfs/deep.zip --script startup/stage3.txt

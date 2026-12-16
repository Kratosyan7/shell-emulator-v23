#!/bin/sh
# Этап 2: параметры командной строки, стартовый скрипт и лог-файл.
# Каждый запуск открывает окно, следующий начинается после его закрытия.
set -u
cd "$(dirname "$0")/.."

rm -f out/stage2.xml
"${PYTHON:-python3}" scripts/make_vfs.py

show() {
    echo "=== ./run.sh run $* ==="
    ./run.sh run "$@"
}

show
show --script startup/stage2.txt
show --log out/stage2.xml --script startup/stage2.txt
show --vfs out/vfs/files.zip --log out/stage2.xml --script startup/exit.txt
show --script startup/missing.txt
show --log README.md

echo "=== out/stage2.xml ==="
cat out/stage2.xml
echo

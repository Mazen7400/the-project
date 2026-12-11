#!/usr/bin/env bash
set -e
gcc -O2 -Wall -Wextra -fPIC -shared core/dynlib.c -o core/dynlib.so
gcc -O2 -Wall -Wextra tests/test_core.c core/dynlib.c -o tests/test_core
./tests/test_core
python3 gui/app.py

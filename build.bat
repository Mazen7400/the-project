@echo off
gcc -O2 -Wall -Wextra -shared core/dynlib.c -o core/dynlib.dll
gcc -O2 -Wall -Wextra tests/test_core.c core/dynlib.c -o tests/test_core.exe
tests\test_core.exe
python gui/app.py

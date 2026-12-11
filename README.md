# Dynamic String and Vector Library (C Core + Python GUI)

## Structure
- `core/dynlib.h` & `core/dynlib.c`: Dynamic integer vector and dynamic string library in C with geometric growth, bounds checking, overflow protection, and live heap telemetry.
- `tests/test_core.c`: Unit tests verifying allocation, resizing, bounds checks, and zero-leak cleanup.
- `gui/app.py`: Python `customtkinter` GUI bound directly to the compiled C library via `ctypes`.
- `build.bat` / `build.sh`: Build, test, and launch scripts.

## Quick Start (Windows)
1. Install GUI dependency: `pip install customtkinter`
2. Run `build.bat` (requires MinGW/GCC in PATH).

# ModCheck

Behaviour and structure checks for small C++ modules (header + implementation).

Requirements: Python 3, and g++ (with C++17 support) and nm on PATH.
Tested with GCC 13.3.0 (Linux) and GCC 16.2.0 (w64devkit, Windows 10).

| Command | Purpose |
|---|---|
| `python run.py` | single-function corpus (initial rule set, `check_v1.py`) |
| `python multi.py` | multi-function corpus (initial rule set) |
| `python v2.py` | revised rule set (`check.py`) on 16 modules |
| `python probe.py` | 14 edge cases for the revised rule set (13 expected to pass) |
| `python run_asan.py`, `python multi.py asan` | AddressSanitizer runs (Linux/WSL) |

Known limitation: output inside an inline function that is never used is not detected.
Some out-of-bounds mutants may survive or be detected depending on memory contents.

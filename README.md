# ModCheck

Behaviour and structure checks for small C++ modules (header + implementation).

Requirements: Python 3, g++ and nm on PATH.

| Command | Reproduces |
|---|---|
| `python run.py` | single-function corpus (initial rule set, `check_v1.py`) |
| `python multi.py` | multi-function corpus (initial rule set) |
| `python v2.py` | extended rule set (`check.py`) |
| `python run_asan.py`, `python multi.py asan` | AddressSanitizer runs (Linux/WSL) |

Some out-of-bounds mutants may survive or be detected depending on memory contents.

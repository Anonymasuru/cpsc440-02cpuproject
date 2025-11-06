# RV32I Single-Cycle Simulator (Python)

This repository contains a single-cycle RV32I simulator implemented in Python.

## Files
- `riscv_sim.py` - CLI simulator. Loads a `prog.hex` file (one 32-bit instruction per line, hex).
- `test_base.hex` - (optional) example test file (use the sample from the course handout).
- `README.md` - this file.

## Usage
Run the simulator on a program:

This Risc-V NumOps simulator was created with the following restrictions:

forbid + - * / % << >> **, int(.., base), bin, hex, format, f‑string numeric formatting, float math in impl. (String concatenation is OK.)

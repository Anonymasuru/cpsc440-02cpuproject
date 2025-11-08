RISC-V 32-bit CPU Simulator

This project implements a functional, single-cycle simulator for a subset of the RISC-V RV32I instruction set architecture (ISA) using Python.

The simulator is designed to process machine code instructions (provided as hexadecimal strings) and execute them against a register file and a byte-addressable memory model.

Core Architecture

The simulation is built around several Python modules that represent the components of a typical CPU pipeline:

CPU Core (cpu_sim.py, Class CPU): Handles the main instruction cycle: Fetch, Decode, Execute, and Write-Back. Manages the Program Counter (pc) and handles control flow (jumps, branches).

Registers (i_register.py, f_register.py): Implements the 32-bit integer register file (x0-x31) and float register file, enforcing that x0 always reads zero.

Memory (cpu_sim.py, Class Memory): Simple byte-addressable memory of 4KB (MEM_SIZE). Supports word-aligned reads and writes (LW, SW).

ALU (arithmetic_logic_unit.py): Contains the logic for all arithmetic, logical, and shift operations, including flag calculation (Zero, Negative, Carry, Overflow).

Utilities (utils.py, bitops.py): Provides helper functions for two's complement conversion, sign extension, and bitvector manipulation.

Supported Instruction Types

The simulator correctly implements the decoding and execution for the following RISC-V instruction types:

R-Type (Register-to-Register): Handles arithmetic and logic instructions like ADD, SUB, AND, OR, XOR, SLL, SRL, and SRA.

I-Type (Immediate): Supports immediate arithmetic (ADDI, ANDI, ORI, XORI), memory loads (LW), and register-indirect jumps (JALR).

S-Type (Store): Implements memory stores, such as SW (Store Word), based on register offset.

U-Type (Upper Immediate): Handles PC-relative addressing and large constant loading with LUI (Load Upper Immediate) and AUIPC (Add Upper Immediate to PC).

B-Type (Branch): Implements conditional branching instructions, including BEQ, BNE, BLT, and BGE.

J-Type (Jump): Supports unconditional jump and link, primarily used for the program HALT/Exit logic (JAL).

Usage

To run a program, you must provide a list of 32-bit instruction hex strings to the CPU instance.
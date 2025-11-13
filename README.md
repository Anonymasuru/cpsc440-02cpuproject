# RISC-V 32-bit CPU Simulator
Program by:

Kevin Tran - Anonymasuru - anony@csu.fullerton.edu

Zero Tsang - Crown-zero - ztsang@csu.fullerton.edu

for Qichao Dong's CPSC 440-02 class.

This project implements a functional, single-cycle simulator for a subset of the RISC-V RV32I instruction set architecture (ISA) using Python.

The simulator is designed to process machine code instructions (provided as hexadecimal strings) and execute them against a register file and a byte-addressable memory model.

## Core Architecture

The simulation is built around several Python modules that represent the components of a typical CPU pipeline:

| Component | File/Class | Description | 
| ----- | ----- | ----- | 
| **CPU Core** | `cpu_sim.py` (Class `CPU`) | Handles the main instruction cycle: Fetch, Decode, Execute, and Write-Back. Manages the Program Counter (`pc`) and handles control flow (jumps, branches). | 
| **Registers** | `i_register.py`, `f_register.py` | Implements the 32-bit integer register file (`x0`-`x31`) and float register file, enforcing that `x0` always reads zero. | 
| **Memory** | `cpu_sim.py` (Class `Memory`) | Simple byte-addressable memory of 4KB (`MEM_SIZE`). Supports word-aligned reads and writes (`LW`, `SW`). | 
| **ALU** | `arithmetic_logic_unit.py` | Contains the logic for all arithmetic, logical, and shift operations, including flag calculation (Zero, Negative, Carry, Overflow). | 
| **Utilities** | `utils.py`, `bitops.py` | Provides helper functions for two's complement conversion, sign extension, and bitvector manipulation. | 

## Supported Instruction Types

The simulator correctly implements the decoding and execution for the following RISC-V instruction types:

| Type | Instructions Supported (Examples) | Key Operations | 
| ----- | ----- | ----- | 
| **R-Type** | ADD, SUB, AND, OR, XOR, SLL, SRL, SRA | Register-to-Register arithmetic and logic. | 
| **I-Type** | ADDI, ANDI, ORI, XORI, LW (Load Word), JALR | Immediate arithmetic and memory loads. | 
| **S-Type** | SW (Store Word) | Memory stores based on register offset. | 
| **U-Type** | LUI (Load Upper Immediate), AUIPC (Add Upper Immediate to PC) | PC-relative addressing and large constant loading. | 
| **B-Type** | BEQ, BNE, BLT, BGE | Conditional branching based on register comparison. | 
| **J-Type** | JAL (used for HALT/Exit logic) | Unconditional jump and link. | 

## Usage

To run a program, you must provide a list of 32-bit instruction hex strings to the CPU instance.

### Running a Program

1. **Initialization:** Create an instance of the `CPU`.

2. **Loading:** Use the `load_prog_hex` method to load your instructions into memory starting at address `0x0`.

3. **Execution:** Call the `run` method.

**Example Program Flow:**

## AI Usage
ChatGPT and Gemini were used throughout various parts of this program for generative and learning purposes. These tools allowed the team to better understand not only how exactly Risc-V architecture works and how to best implement it, but also coding practices and methods to achieve certain goals in the program and accomplish certain tasks. However, the natural consequence is that AI programming can likely be detected throughout the program, but the core concepts, ideas, and fine details were derived from the team in order to achieve the assignment objective.

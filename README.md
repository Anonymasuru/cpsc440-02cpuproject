RISC-V 32-bit CPU Simulator

This project implements a functional, single-cycle simulator for a subset of the RISC-V RV32I instruction set architecture (ISA) using Python.

The simulator is designed to process machine code instructions (provided as hexadecimal strings) and execute them against a register file and a byte-addressable memory model.

Core Architecture

The simulation is built around several Python modules that represent the components of a typical CPU pipeline:

Component

File/Class

Description

CPU Core

cpu_sim.py (Class CPU)

Handles the main instruction cycle: Fetch, Decode, Execute, and Write-Back. Manages the Program Counter (pc) and handles control flow (jumps, branches).

Registers

i_register.py, f_register.py

Implements the 32-bit integer register file (x0-x31) and float register file, enforcing that x0 always reads zero.

Memory

cpu_sim.py (Class Memory)

Simple byte-addressable memory of 4KB (MEM_SIZE). Supports word-aligned reads and writes (LW, SW).

ALU

arithmetic_logic_unit.py

Contains the logic for all arithmetic, logical, and shift operations, including flag calculation (Zero, Negative, Carry, Overflow).

Utilities

utils.py, bitops.py

Provides helper functions for two's complement conversion, sign extension, and bitvector manipulation.

Supported Instruction Types

The simulator correctly implements the decoding and execution for the following RISC-V instruction types:

Type

Instructions Supported (Examples)

Key Operations

R-Type

ADD, SUB, AND, OR, XOR, SLL, SRL, SRA

Register-to-Register arithmetic and logic.

I-Type

ADDI, ANDI, ORI, XORI, LW (Load Word), JALR

Immediate arithmetic and memory loads.

S-Type

SW (Store Word)

Memory stores based on register offset.

U-Type

LUI (Load Upper Immediate), AUIPC (Add Upper Immediate to PC)

PC-relative addressing and large constant loading.

B-Type

BEQ, BNE, BLT, BGE

Conditional branching based on register comparison.

J-Type

JAL (used for HALT/Exit logic)

Unconditional jump and link.

Usage

To run a program, you must provide a list of 32-bit instruction hex strings to the CPU instance.

Running a Program

Initialization: Create an instance of the CPU.

Loading: Use the load_prog_hex method to load your instructions into memory starting at address 0x0.

Execution: Call the run method.

Example Program Flow:

# Assuming 'cpu' is an instance of the CPU class
# Example instructions: ADDI x1, x0, 10
program_hex = [
    "00a02513", # ADDI x10, x0, 10
    "00b50593", # ADDI x11, x1, 11
    "0000006F"  # HALT (JAL x0, 0)
]

cpu.load_prog_hex(program_hex)
cpu.run() 

# Check register results
print(f"Register x10 value: {cpu.regs[10]}")


The simulator will execute instructions until it encounters the HALT instruction (0x0000006F) or exceeds the defined max_steps limit.
# cpu_sim.py

import register_file as rf
import memory_interface as mem_if
import arithmetic_logic_unit as alu
import bitops as bop
import utils as ut

XLEN = 32

class CPU:
    """
    A simple RISC-V 32-bit CPU simulator.
    Implements the fetch-decode-execute cycle.
    """
    def __init__(self, memory_size=1024*1024):
        self.regs = rf.IntegerRegisterFile(xlen=XLEN)
        self.mem = mem_if.Memory(size=memory_size)
        self.pc = 0x0
        self.running = True
        self.max_steps = 0
        self.steps = 0

    def load_prog_hex(self, lines, base_addr=0):
        """Loads a program (list of hex strings) into memory."""
        self.mem.load_prog_hex(lines, base_addr)

    def fetch(self):
        """Fetches the instruction from memory at the current PC."""
        if not self.running:
            return None
        try:
            instr = self.mem.load_word(self.pc)
            return instr
        except IndexError:
            print(f"Error: PC {self.pc:08X} out of memory range.")
            self.running = False
            return None

    def decode(self, instruction):
        """Decodes the instruction into fields based on RISC-V ISA formats."""
        if instruction is None:
            return None

        # Opcode is always bits 6:0
        opcode = instruction & 0x7F
        
        # General fields
        rd = (instruction >> 7) & 0x1F
        funct3 = (instruction >> 12) & 0x7
        rs1 = (instruction >> 15) & 0x1F
        rs2 = (instruction >> 20) & 0x1F
        funct7 = (instruction >> 25) & 0x7F

        # Immediate fields - calculated based on instruction type
        imm = 0
        
        # R-type (Register-Register)
        if opcode == 0x33:
            # All fields are extracted above
            pass
        
        # I-type (Immediate, Load, JALR)
        elif opcode in [0x13, 0x03, 0x67]:
            imm_11_0 = (instruction >> 20) & 0xFFF
            # Sign extend 12-bit immediate
            imm_bits = bop.str_to_bits(ut.encoded_twos_complement(imm_11_0)['bin'][-12:]) # Get last 12 bits
            imm_bits_ext = bop.sign_extend(imm_bits, XLEN)
            imm = ut.decoded_twos_complement(imm_bits_ext)

        # S-type (Store)
        elif opcode == 0x23:
            imm_11_5 = (instruction >> 25) & 0x7F
            imm_4_0 = (instruction >> 7) & 0x1F
            imm_val = (imm_11_5 << 5) | imm_4_0
            # Sign extend 12-bit immediate
            imm_bits = bop.str_to_bits(ut.encoded_twos_complement(imm_val)['bin'][-12:])
            imm_bits_ext = bop.sign_extend(imm_bits, XLEN)
            imm = ut.decoded_twos_complement(imm_bits_ext)

        # B-type (Branch)
        elif opcode == 0x63:
            imm_12 = (instruction >> 31) & 0x1
            imm_10_5 = (instruction >> 25) & 0x3F
            imm_4_1 = (instruction >> 8) & 0xF
            imm_11 = (instruction >> 7) & 0x1
            
            imm_val = (imm_12 << 12) | (imm_11 << 11) | (imm_10_5 << 5) | (imm_4_1 << 1)
            # Sign extend 13-bit immediate (imm_val has LSB 0)
            imm_bits = bop.str_to_bits(ut.encoded_twos_complement(imm_val)['bin'][-13:])
            imm_bits_ext = bop.sign_extend(imm_bits, XLEN)
            imm = ut.decoded_twos_complement(imm_bits_ext)

        # U-type (LUI, AUIPC)
        elif opcode in [0x37, 0x17]:
            imm_31_12 = instruction & 0xFFFFF000
            # The immediate is already left-shifted by 12, no need to sign-extend for U-type
            imm = imm_31_12

        # J-type (JAL)
        elif opcode == 0x6F:
            imm_20 = (instruction >> 31) & 0x1
            imm_10_1 = (instruction >> 21) & 0x3FF
            imm_11 = (instruction >> 20) & 0x1
            imm_19_12 = (instruction >> 12) & 0xFF
            
            imm_val = (imm_20 << 20) | (imm_19_12 << 12) | (imm_11 << 11) | (imm_10_1 << 1)
            # Sign extend 21-bit immediate (imm_val has LSB 0)
            imm_bits = bop.str_to_bits(ut.encoded_twos_complement(imm_val)['bin'][-21:])
            imm_bits_ext = bop.sign_extend(imm_bits, XLEN)
            imm = ut.decoded_twos_complement(imm_bits_ext)
            
        else:
            print(f"Error: Unknown opcode {opcode:02X}")
            return None

        return {
            "opcode": opcode,
            "rd": rd,
            "funct3": funct3,
            "rs1": rs1,
            "rs2": rs2,
            "funct7": funct7,
            "imm": imm,
            "instruction_hex": f"{instruction:08X}"
        }

    def execute(self, decoded_instr):
        """Executes the decoded instruction."""
        if decoded_instr is None:
            return

        opcode = decoded_instr["opcode"]
        rd = decoded_instr["rd"]
        funct3 = decoded_instr["funct3"]
        rs1_idx = decoded_instr["rs1"]
        rs2_idx = decoded_instr["rs2"]
        funct7 = decoded_instr["funct7"]
        imm = decoded_instr["imm"]
        
        # Read operands from register file
        rs1_val_int = self.regs.read(rs1_idx)
        rs2_val_int = self.regs.read(rs2_idx)

        # Convert to bitvectors for ALU operations
        rs1_bvec = bop.str_to_bits(ut.encoded_twos_complement(rs1_val_int)['bin'])
        rs2_bvec = bop.str_to_bits(ut.encoded_twos_complement(rs2_val_int)['bin'])
        imm_bvec = bop.str_to_bits(ut.encoded_twos_complement(imm)['bin'])
        
        next_pc = self.pc + 4

        # R-Type Instructions (Opcode 0x33)
        if opcode == 0x33:
            result_bvec = None
            if funct3 == 0x0 and funct7 == 0x00: # ADD
                result_bvec, _ = alu.ADD(rs1_bvec, rs2_bvec)
            elif funct3 == 0x0 and funct7 == 0x20: # SUB
                result_bvec, _ = alu.SUB(rs1_bvec, rs2_bvec)
            elif funct3 == 0x4 and funct7 == 0x00: # XOR
                result_bvec = [alu.XOR(rs1_bvec[i], rs2_bvec[i]) for i in range(XLEN)]
            elif funct3 == 0x6 and funct7 == 0x00: # OR
                result_bvec = [alu.OR(rs1_bvec[i], rs2_bvec[i]) for i in range(XLEN)]
            elif funct3 == 0x7 and funct7 == 0x00: # AND
                result_bvec = [alu.AND(rs1_bvec[i], rs2_bvec[i]) for i in range(XLEN)]
            elif funct3 == 0x1 and funct7 == 0x00: # SLL
                shift_amount = rs2_val_int & (XLEN - 1) # Only bottom 5 bits for 32-bit
                result_bvec = alu.SLL(rs1_bvec, shift_amount)
            elif funct3 == 0x5 and funct7 == 0x00: # SRL
                shift_amount = rs2_val_int & (XLEN - 1)
                result_bvec = alu.SRL(rs1_bvec, shift_amount)
            elif funct3 == 0x5 and funct7 == 0x20: # SRA
                shift_amount = rs2_val_int & (XLEN - 1)
                result_bvec = alu.SRA(rs1_bvec, shift_amount)
            # Add more R-type instructions (SLT, SLTU, MUL, DIV, etc.) here if implemented in ALU
            
            if result_bvec:
                result_int = ut.decoded_twos_complement(result_bvec)
                self.regs.write(rd, result_int)

        # I-Type Instructions (Opcode 0x13, 0x03, 0x67)
        elif opcode == 0x13: # Arithmetic/Logical Immediate
            result_bvec = None
            if funct3 == 0x0: # ADDI
                result_bvec, _ = alu.ADD(rs1_bvec, imm_bvec)
            elif funct3 == 0x4: # XORI
                result_bvec = [alu.XOR(rs1_bvec[i], imm_bvec[i]) for i in range(XLEN)]
            elif funct3 == 0x6: # ORI
                result_bvec = [alu.OR(rs1_bvec[i], imm_bvec[i]) for i in range(XLEN)]
            elif funct3 == 0x7: # ANDI
                result_bvec = [alu.AND(rs1_bvec[i], imm_bvec[i]) for i in range(XLEN)]
            elif funct3 == 0x1 and funct7 == 0x00: # SLLI
                shift_amount = imm & (XLEN - 1)
                result_bvec = alu.SLL(rs1_bvec, shift_amount)
            elif funct3 == 0x5 and funct7 == 0x00: # SRLI
                shift_amount = imm & (XLEN - 1)
                result_bvec = alu.SRL(rs1_bvec, shift_amount)
            elif funct3 == 0x5 and funct7 == 0x20: # SRAI
                shift_amount = imm & (XLEN - 1)
                result_bvec = alu.SRA(rs1_bvec, shift_amount)
            # Add SLTI, SLTIU here
                
            if result_bvec:
                result_int = ut.decoded_twos_complement(result_bvec)
                self.regs.write(rd, result_int)

        elif opcode == 0x03: # Load Instructions (LW)
            if funct3 == 0x2: # LW
                address = rs1_val_int + imm
                try:
                    loaded_data = self.mem.load_word(address)
                    self.regs.write(rd, loaded_data)
                except IndexError:
                    print(f"Error: Load address {address:08X} out of memory range.")
                    self.running = False

        elif opcode == 0x67: # JALR (Jump and Link Register)
            target_address = (rs1_val_int + imm) & 0xFFFFFFFE # Clear LSB
            self.regs.write(rd, next_pc)
            next_pc = target_address
            
        # S-Type Instructions (Opcode 0x23)
        elif opcode == 0x23: # Store Instructions (SW)
            if funct3 == 0x2: # SW
                address = rs1_val_int + imm
                store_data = rs2_val_int
                try:
                    self.mem.store_word(address, store_data)
                except IndexError:
                    print(f"Error: Store address {address:08X} out of memory range.")
                    self.running = False
        
        # B-Type Instructions (Opcode 0x63)
        elif opcode == 0x63: # Branch Instructions
            branch_taken = False
            
            if funct3 == 0x0: # BEQ
                branch_taken = (rs1_val_int == rs2_val_int)
            elif funct3 == 0x1: # BNE
                branch_taken = (rs1_val_int != rs2_val_int)
            # Add BLT, BGE, BLTU, BGEU here

            if branch_taken:
                next_pc = self.pc + imm
            
        # U-Type Instructions (Opcode 0x37, 0x17)
        elif opcode == 0x37: # LUI (Load Upper Immediate)
            self.regs.write(rd, imm)

        elif opcode == 0x17: # AUIPC (Add Upper Immediate to PC)
            self.regs.write(rd, self.pc + imm)
            
        # J-Type Instructions (Opcode 0x6F)
        elif opcode == 0x6F: # JAL (Jump and Link)
            if rd != 0:
                self.regs.write(rd, next_pc)
            if imm == 0 and rd == 0: # JAL x0, 0 is a common HALT convention
                self.running = False
                print("--- HALT instruction encountered ---")
            else:
                next_pc = self.pc + imm

        # Handle unknown instructions
        else:
            print(f"Error: Unimplemented or invalid opcode {opcode:02X} at PC {self.pc:08X}")
            self.running = False

        self.pc = next_pc

    def step(self):
        """Performs a single instruction cycle (fetch, decode, execute)."""
        if not self.running:
            return False
            
        self.steps += 1
        if self.max_steps > 0 and self.steps > self.max_steps:
            print(f"Max steps ({self.max_steps}) reached.")
            self.running = False
            return False

        instr = self.fetch()
        if instr is None:
            return False
            
        decoded = self.decode(instr)
        # Optional: Add detailed instruction tracing here
        # print(f"PC={self.pc:08X}: {decoded_instr['instruction_hex']} (Opcode={decoded_instr['opcode']:02X}...)")
        self.execute(decoded)

        return self.running

    def run(self, max_steps=1000):
        """Runs the CPU until halt or max_steps reached."""
        self.max_steps = max_steps
        self.steps = 0
        print("Starting CPU simulation...")
        
        while self.running and self.steps < self.max_steps:
            self.step()
            
        print("Simulation finished.")
        print(f"Total steps: {self.steps}")
        print(f"Final PC: {self.pc:08X}")
        print("\n--- Final Register Dump ---")
        self.regs.dump()
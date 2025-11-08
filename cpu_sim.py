import arithmetic_logic_unit as alu
import bitops as bop
import f_register as fr
import i_register as ir # Corrected spelling for 'i_register'
import utils as ut      # Alias 'ut' is used for utility functions

# --- Constants ---
XLEN = 32
MEM_SIZE = 1024 * 4  # 4KB of memory for simplicity (4096 bytes)

# --- Memory Model ---
class Memory:
    """Simple byte-addressable memory model."""
    def __init__(self, size=MEM_SIZE):
        self.data = [0] * size

    def read_word(self, address):
        """Reads a 32-bit word (4 bytes) from a word-aligned address."""
        if address % 4 != 0 or address < 0 or address + 3 >= len(self.data):
            # Return 0s on invalid read
            return bop.init_bitvector()

        word_bits = []
        for i in range(4):
            # Fetch the byte value (0-255)
            byte = self.data[address + i]
            # Convert to 8-bit list of bits
            byte_bits = [int(bit) for bit in bin(byte)[2:].zfill(8)]
            word_bits.extend(byte_bits)
            
        return word_bits

    def write_word(self, address, data_bits):
        """Writes a 32-bit word (4 bytes) to a word-aligned address."""
        if address % 4 != 0 or address < 0 or address + 3 >= len(self.data) or len(data_bits) != XLEN:
            return

        for i in range(4):
            byte_bits = data_bits[i*8 : (i+1)*8]
            # Convert 8 bits to integer byte value
            byte_val = sum(bit * (2**(7-j)) for j, bit in enumerate(byte_bits))
            self.data[address + i] = byte_val

# --- CPU Core (Renamed to 'CPU' for test_cpu.py compatibility) ---
class CPU:
    """
    A simple 32-bit RISC-V CPU Core Simulator.
    """
    def __init__(self):
        self.pc = 0
        self.integer_regs = ir.IntegerRegister(num_registers=32)
        self.regs = self.integer_regs.regs # Expose the raw list of integer values for testing assert statements
        
        self.float_regs = fr.FloatRegister(num_registers=32)
        self.memory = Memory()
        self.flags = {"N": 0, "Z": 0, "C": 0, "V": 0}
        self.halted = False
        self.pc_next = 0 # Initialize pc_next

        print("RISC-V 32-bit CPU Simulator Initialized.")

    # --- Test Compatibility Methods ---

    def load_prog_hex(self, hex_program):
        """Loads a program given as a list of hex strings into memory starting at address 0."""
        address = 0
        for hex_instr in hex_program:
            instr_val = int(hex_instr, 16)
            instr_str = bin(instr_val)[2:].zfill(XLEN)
            instr_bits = bop.str_to_bits(instr_str)
            
            self.memory.write_word(address, instr_bits)
            address += 4
        self.pc = 0 # Reset PC after loading

    def run(self, max_steps=500):
        """Executes the program cycle by cycle."""
        self.halted = False
        step = 0
        while not self.halted and step < max_steps:
            self.run_one_cycle()
            step += 1
        if step == max_steps:
            print(f"Execution stopped due to max_steps limit.")

    # --- Pipeline Stages ---
        
    def _fetch(self):
        """Reads the 32-bit instruction from memory at PC."""
        if self.pc >= MEM_SIZE or self.pc < 0:
            self.halted = True
            return bop.init_bitvector()
            
        instruction_bits = self.memory.read_word(self.pc)
        self.pc_next = self.pc + 4 # Default to next sequential instruction
        return instruction_bits

    def _decode(self, instruction_bits):
        """Decodes the instruction and extracts fields."""
        if not any(instruction_bits): 
            return {"type": "HALT"}
            
        instr_int = ut.decoded_twos_complement(instruction_bits) 
        opcode = instr_int & 0x7F
        
        # --- R-Type: ADD, SUB, SLL, SRL, SRA, AND, OR, XOR (opcode 0x33) ---
        if opcode == 0x33:
            rd = (instr_int >> 7) & 0x1F
            funct3 = (instr_int >> 12) & 0x7
            rs1 = (instr_int >> 15) & 0x1F
            rs2 = (instr_int >> 20) & 0x1F
            funct7 = (instr_int >> 25) & 0x7F
            
            return {"type": "R", "rd": rd, "rs1_idx": rs1, "rs2_idx": rs2, 
                    "funct3": funct3, "funct7": funct7}
        
        # --- I-Type: ADDI, ANDI, ORI, XORI, LW, JALR (opcode 0x13, 0x03, 0x67) ---
        if opcode in [0x13, 0x03, 0x67]:
            rd = (instr_int >> 7) & 0x1F
            funct3 = (instr_int >> 12) & 0x7
            rs1 = (instr_int >> 15) & 0x1F
            
            imm_field_bits = instruction_bits[0:12]
            imm = ut.decoded_twos_complement(bop.sign_extend(imm_field_bits, XLEN))
            
            return {"type": "I", "opcode": opcode, "rd": rd, "rs1_idx": rs1, "funct3": funct3, 
                    "imm": imm}
        
        # --- S-Type: SW (opcode 0x23) ---
        if opcode == 0x23:
            imm_11_5 = (instr_int >> 25) & 0x7F
            rs2 = (instr_int >> 20) & 0x1F
            rs1 = (instr_int >> 15) & 0x1F
            funct3 = (instr_int >> 12) & 0x7
            imm_4_0 = (instr_int >> 7) & 0x1F
            
            imm_val = (imm_11_5 << 5) | imm_4_0
            imm_bits = bop.str_to_bits(bin(imm_val)[2:].zfill(12))
            imm = ut.decoded_twos_complement(bop.sign_extend(imm_bits, XLEN))
            
            return {"type": "S", "rs1_idx": rs1, "rs2_idx": rs2, "funct3": funct3, "imm": imm}

        # --- U-Type: LUI, AUIPC (opcode 0x37, 0x17) ---
        if opcode in [0x37, 0x17]:
            rd = (instr_int >> 7) & 0x1F
            # Immediate is the upper 20 bits (already shifted left by 12)
            imm = instr_int & 0xFFFFF000 
            
            return {"type": "U", "opcode": opcode, "rd": rd, "imm": imm}

        # --- B-Type: BEQ, BNE, BLT, BGE, BLTU, BGEU (opcode 0x63) ---
        if opcode == 0x63:
            rs1 = (instr_int >> 15) & 0x1F
            rs2 = (instr_int >> 20) & 0x1F
            funct3 = (instr_int >> 12) & 0x7
            
            # B-Type Immediate Assembly (13 bits: [12|10:5|4:1|11|0])
            imm_12 = (instr_int >> 31) & 0x1
            imm_10_5 = (instr_int >> 25) & 0x3F
            imm_4_1 = (instr_int >> 8) & 0xF
            imm_11 = (instr_int >> 7) & 0x1
            
            imm_val = (imm_12 << 12) | (imm_11 << 11) | (imm_10_5 << 5) | (imm_4_1 << 1)
            
            # Sign extend 13-bit value to 32-bit
            imm_bits = bop.str_to_bits(bin(imm_val)[2:].zfill(13))
            imm = ut.decoded_twos_complement(bop.sign_extend(imm_bits, XLEN))

            return {"type": "B", "funct3": funct3, "rs1_idx": rs1, "rs2_idx": rs2, "imm": imm}

        # --- J-Type: JAL (opcode 0x6F) ---
        if opcode == 0x6F:
             rd = (instr_int >> 7) & 0x1F
             # HALT is defined as JAL x0, 0 in test_cpu.py
             if rd == 0 and instr_int == 0x0000006F: 
                 return {"type": "HALT"}
             
        return {"type": "UNKNOWN", "opcode": opcode}


    def _execute(self, instruction, current_pc):
        """Executes the instruction using ALU and Memory."""
        result = None
        alu_flags = None
        write_rd = False
        rd_idx = instruction.get("rd")
        
        # --- Helper for Register Read (returns value as 32-bit list of bits) ---
        def get_reg_bits(idx):
            val_int = self.integer_regs.read(idx)
            # CONVERSION: Convert stored Python integer back to bitvector
            encoded_val = ut.encoded_twos_complement(val_int)
            return bop.str_to_bits(encoded_val["bin"])
            
        # --- Helper for Register Read (returns value as signed Python integer) ---
        def get_reg_int(idx):
            return self.integer_regs.read(idx)

        # --- Execution Logic ---

        if instruction["type"] == "HALT":
            self.halted = True
            return

        elif instruction["type"] == "R":
            # R-Type Arithmetic/Logic
            rs1_bits = get_reg_bits(instruction["rs1_idx"])
            rs2_bits = get_reg_bits(instruction["rs2_idx"])
            write_rd = True
            
            if instruction["funct3"] == 0x0: # ADD/SUB
                if instruction["funct7"] == 0x00: # ADD
                    result, alu_flags = alu.ADD(rs1_bits, rs2_bits)
                elif instruction["funct7"] == 0x20: # SUB
                    result, alu_flags = alu.SUB(rs1_bits, rs2_bits)
            elif instruction["funct3"] == 0x7: # AND
                result = [alu.AND(a, b) for a, b in zip(rs1_bits, rs2_bits)]
            elif instruction["funct3"] == 0x6: # OR
                result = [alu.OR(a, b) for a, b in zip(rs1_bits, rs2_bits)]
            elif instruction["funct3"] == 0x4: # XOR
                result = [alu.XOR(a, b) for a, b in zip(rs1_bits, rs2_bits)]
            elif instruction["funct3"] == 0x1: # SLL
                shamt = get_reg_int(instruction["rs2_idx"]) & 0x1F
                result = alu.SLL(rs1_bits, shamt)
            elif instruction["funct3"] == 0x5: # SRL/SRA
                shamt = get_reg_int(instruction["rs2_idx"]) & 0x1F
                if instruction["funct7"] == 0x00: # SRL
                    result = alu.SRL(rs1_bits, shamt)
                elif instruction["funct7"] == 0x20: # SRA
                    result = alu.SRA(rs1_bits, shamt)

        elif instruction["type"] == "I":
            imm = instruction["imm"]
            rs1_bits = get_reg_bits(instruction["rs1_idx"]) # Used for ALU ops
            rs1_val_int = get_reg_int(instruction["rs1_idx"]) # Used for address/target calc
            write_rd = True
            
            if instruction["opcode"] == 0x13: # ADDI, ANDI, ORI, XORI
                imm_bits = bop.str_to_bits(ut.encoded_twos_complement(imm)["bin"])
                if instruction["funct3"] == 0x0: # ADDI
                    result, alu_flags = alu.ADD(rs1_bits, imm_bits)
                elif instruction["funct3"] == 0x7: # ANDI
                    result = [alu.AND(a, b) for a, b in zip(rs1_bits, imm_bits)]
                elif instruction["funct3"] == 0x6: # ORI
                    result = [alu.OR(a, b) for a, b in zip(rs1_bits, imm_bits)]
                elif instruction["funct3"] == 0x4: # XORI
                    result = [alu.XOR(a, b) for a, b in zip(rs1_bits, imm_bits)]
            
            elif instruction["opcode"] == 0x03 and instruction["funct3"] == 0x2: # LW (Load Word)
                address = rs1_val_int + imm
                result = self.memory.read_word(address)
                write_rd = True
            
            elif instruction["opcode"] == 0x67 and instruction["funct3"] == 0x0: # JALR
                target_address = (rs1_val_int + imm) & ~1
                self.pc_next = target_address
                pc_plus_4 = ut.encoded_twos_complement(current_pc + 4)["bin"]
                result = bop.str_to_bits(pc_plus_4)
                write_rd = True

        elif instruction["type"] == "S":
            # SW (Store Word)
            rs1_val_int = get_reg_int(instruction["rs1_idx"])
            rs2_bits = get_reg_bits(instruction["rs2_idx"]) # Value to store (as bits)
            
            address = rs1_val_int + instruction["imm"]
            if instruction["funct3"] == 0x2: # SW
                self.memory.write_word(address, rs2_bits)
                write_rd = False

        elif instruction["type"] == "U":
            imm = instruction["imm"]
            write_rd = True
            
            if instruction["opcode"] == 0x37: # LUI
                result_int = imm
            elif instruction["opcode"] == 0x17: # AUIPC
                # FIX: Use current_pc (the instruction address) for AUIPC calculation
                result_int = (current_pc + imm)
                
            # Convert final integer result back to bitvector
            result = bop.str_to_bits(ut.encoded_twos_complement(result_int)["bin"])

        elif instruction["type"] == "B":
            # Branch Instructions
            rs1_val_int = get_reg_int(instruction["rs1_idx"])
            rs2_val_int = get_reg_int(instruction["rs2_idx"])
            imm = instruction["imm"]
            branch_taken = False
            
            if instruction["funct3"] == 0x0: # BEQ
                if rs1_val_int == rs2_val_int:
                    branch_taken = True
            elif instruction["funct3"] == 0x1: # BNE
                if rs1_val_int != rs2_val_int:
                    branch_taken = True
            elif instruction["funct3"] == 0x4: # BLT (Signed)
                if rs1_val_int < rs2_val_int:
                    branch_taken = True
            elif instruction["funct3"] == 0x5: # BGE (Signed)
                if rs1_val_int >= rs2_val_int:
                    branch_taken = True
            # For BLTU/BGEU, need to treat inputs as unsigned: 
            # ut.decoded_twos_complement(get_reg_bits(idx), signed=False)

            if branch_taken:
                # Target is instruction PC + immediate offset
                self.pc_next = current_pc + imm 
            # If not taken, self.pc_next remains PC + 4 (set in _fetch)
            
            write_rd = False

        # --- Write Back ---
        if alu_flags:
            self.flags = alu_flags
            
        if write_rd and result is not None:
            # Result is a bitvector list. Convert it to integer for storage.
            result_int = ut.decoded_twos_complement(result)
            self.integer_regs.write(rd_idx, result_int)


    def run_one_cycle(self):
        """Simulates one clock cycle of the CPU (Fetch, Decode, Execute)."""
        if self.halted:
            return

        # 1. Fetch
        instruction_bits = self._fetch()
        current_pc = self.pc # Save instruction's PC before incrementing self.pc
        self.pc = self.pc_next # Default PC update (PC = PC + 4)
        
        # 2. Decode
        instruction = self._decode(instruction_bits)
        
        # 3. Execute
        # Pass current_pc so AUIPC and Branch calculations use the correct base address.
        self._execute(instruction, current_pc) 
        
        # 4. Final PC Update (only if a branch/jump instruction changed self.pc_next)
        if self.pc != self.pc_next:
            self.pc = self.pc_next
        
        # Enforce x0 = 0
        self.integer_regs.write(0, 0)
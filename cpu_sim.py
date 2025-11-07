# cpu_sim.py
import arithmetic_logic_unit as alu
import encoder_decoder_module as encdec  # your encoder/decoder helper file
XLEN = 32

class Memory:
    def __init__(self, size=1024 * 1024):
        self.mem = bytearray(size)

    def load_word(self, addr):
        # little-endian 32-bit load
        return int.from_bytes(self.mem[addr:addr+4], "little")

    def store_word(self, addr, value):
        self.mem[addr:addr+4] = (value & 0xFFFFFFFF).to_bytes(4, "little", signed=False)

    def load_prog_hex(self, lines, base_addr=0):
        addr = base_addr
        for line in lines:
            line = line.strip()
            if not line:
                continue
            # Accept both forms: 0x... or plain hex
            if line.startswith("0x") or line.startswith("0X"):
                val = int(line, 16)
            else:
                val = int(line, 16)
            self.store_word(addr, val)
            addr += 4

class IntegerRegister:
    def __init__(self, num_registers=32, xlen=32):
        self.num_registers = num_registers
        self.xlen = xlen
        self.regs = [0] * num_registers

    def read(self, idx):
        return 0 if idx == 0 else self.regs[idx]

    def write(self, idx, value):
        if idx != 0:
            self.regs[idx] = value & ((1 << self.xlen) - 1)

    def encoded_twos_complement(self, value):
        overflow = value < -(2 ** (self.xlen - 1)) or value > (2 ** (self.xlen - 1)) - 1
        neg = value < 0
        magnitude = -value if neg else value
        bits = [(magnitude >> i) & 1 for i in reversed(range(self.xlen))]
        if neg:
            bits = alu.twos_complement(bits)
        bits = self.sign_extend(bits, self.xlen)
        bin_str = self.bits_to_str(bits)
        hex_str = self.bits_to_hex(bits)
        return {"bin": bin_str, "hex": hex_str, "overflow": overflow}

    def decoded_twos_complement(self, bits):
        # if string, convert to list of bits
        if isinstance(bits, str):
            bits = self.str_to_bits(bits)
        neg = bits[0] == 1
        mag_bits = self.twos_complement(bits) if neg else bits
        result = 0
        for bit in mag_bits:
            result = (result * 2) + bit
        if neg:
            result = -result
        return result

    # helpers
    def sign_extend(self, bits, target_length):
        current_len = len(bits)
        if current_len >= target_length:
            return bits[-target_length:]
        return [bits[0]] * (target_length - current_len) + bits

    def zero_extend(self, bits, target_length):
        current_len = len(bits)
        if current_len >= target_length:
            return bits[-target_length:]
        return [0] * (target_length - current_len) + bits

    def bits_to_str(self, bits):
        chunks = [''.join(str(b) for b in bits[i:i+8]) for i in range(0, len(bits), 8)]
        return '_'.join(chunks)

    def bits_to_hex(self, bits):
        nibble_to_hex = {
            (0,0,0,0): '0', (0,0,0,1): '1', (0,0,1,0): '2', (0,0,1,1): '3',
            (0,1,0,0): '4', (0,1,0,1): '5', (0,1,1,0): '6', (0,1,1,1): '7',
            (1,0,0,0): '8', (1,0,0,1): '9', (1,0,1,0): 'A', (1,0,1,1): 'B',
            (1,1,0,0): 'C', (1,1,0,1): 'D', (1,1,1,0): 'E', (1,1,1,1): 'F'
        }
        return ''.join(nibble_to_hex[tuple(bits[i:i+4])] for i in range(0, len(bits), 4))

    def str_to_bits(self, bitstr):
        cleaned = bitstr.replace('_', '')
        if not all(c in '01' for c in cleaned):
            raise ValueError("Bit string contains invalid characters")
        return [int(c) for c in cleaned]

class FloatRegister:
    def __init__(self, num_registers=32):
        self.num_registers = num_registers
        self.regs = [0.0] * num_registers

    def read(self, idx):
        return 0.0 if idx == 0 else self.regs[idx]

    def write(self, idx, value):
        if idx != 0:
            self.regs[idx] = float(value)
    
    # stub, wip

class CPU:
    def __init__(self):
        self.regs = [0] * 32
        self.pc = 0
        self.mem = Memory()

    def load_prog_hex(self, lines, base_addr=0):
        self.mem.load_prog_hex(lines, base_addr)
        self.pc = base_addr

    def fetch(self):
        return self.mem.load_word(self.pc)

    def run(self, max_steps=1000):
        def sign_extend(value, bits):
            sign = 1 << (bits - 1)
            return (value & (sign - 1)) - (value & sign)

        for step in range(max_steps):
            instr = self.fetch()
            opcode = instr & 0x7F
            rd = (instr >> 7) & 0x1F
            funct3 = (instr >> 12) & 0x7
            rs1 = (instr >> 15) & 0x1F
            rs2 = (instr >> 20) & 0x1F
            funct7 = (instr >> 25) & 0x7F

            next_pc = (self.pc + 4) & 0xFFFFFFFF

            # ---- R-type (0x33) ----
            if opcode == 0x33:
                if funct3 == 0x0:
                    if funct7 == 0x00:
                        # ADD
                        self.regs[rd] = (self.regs[rs1] + self.regs[rs2]) & 0xFFFFFFFF
                    elif funct7 == 0x20:
                        # SUB
                        self.regs[rd] = (self.regs[rs1] - self.regs[rs2]) & 0xFFFFFFFF
                elif funct3 == 0x7:  # AND
                    self.regs[rd] = self.regs[rs1] & self.regs[rs2]
                elif funct3 == 0x6:  # OR
                    self.regs[rd] = self.regs[rs1] | self.regs[rs2]
                elif funct3 == 0x4:  # XOR
                    self.regs[rd] = self.regs[rs1] ^ self.regs[rs2]
                elif funct3 == 0x1:  # SLL
                    sh = self.regs[rs2] & 0x1F
                    self.regs[rd] = (self.regs[rs1] << sh) & 0xFFFFFFFF
                elif funct3 == 0x5:
                    sh = self.regs[rs2] & 0x1F
                    if funct7 == 0x00:
                        # SRL logical
                        self.regs[rd] = (self.regs[rs1] % (1 << 32)) >> sh
                    elif funct7 == 0x20:
                        # SRA arithmetic
                        self.regs[rd] = (self.regs[rs1] >> sh) & 0xFFFFFFFF

            # ---- I-type (0x13) arithmetic immediate ----
            elif opcode == 0x13:
                imm12 = (instr >> 20) & 0xFFF
                imm = sign_extend(imm12, 12)
                if funct3 == 0x0:  # ADDI
                    self.regs[rd] = (self.regs[rs1] + imm) & 0xFFFFFFFF
                elif funct3 == 0x7:  # ANDI
                    self.regs[rd] = self.regs[rs1] & imm
                elif funct3 == 0x6:  # ORI
                    self.regs[rd] = self.regs[rs1] | imm
                elif funct3 == 0x4:  # XORI
                    self.regs[rd] = self.regs[rs1] ^ imm
                elif funct3 == 0x1:  # SLLI (shamt in imm[4:0])
                    sh = imm12 & 0x1F
                    self.regs[rd] = (self.regs[rs1] << sh) & 0xFFFFFFFF
                elif funct3 == 0x5:
                    sh = imm12 & 0x1F
                    if funct7 == 0x00:
                        self.regs[rd] = (self.regs[rs1] % (1 << 32)) >> sh
                    elif funct7 == 0x20:
                        self.regs[rd] = (self.regs[rs1] >> sh) & 0xFFFFFFFF

            # ---- I-type loads (0x03) LW ----
            elif opcode == 0x03:
                imm12 = (instr >> 20) & 0xFFF
                imm = sign_extend(imm12, 12)
                addr = (self.regs[rs1] + imm) & 0xFFFFFFFF
                self.regs[rd] = self.mem.load_word(addr)

            # ---- S-type store (0x23) SW ----
            elif opcode == 0x23:
                imm11_5 = (instr >> 25) & 0x7F
                imm4_0 = (instr >> 7) & 0x1F
                imm = (imm11_5 << 5) | imm4_0
                imm = sign_extend(imm, 12)
                addr = (self.regs[rs1] + imm) & 0xFFFFFFFF
                self.mem.store_word(addr, self.regs[rs2])

            # ---- B-type branch (0x63) ----
            elif opcode == 0x63:
                # imm[12|10:5|4:1|11] packed across instr bits
                imm12 = (instr >> 31) & 0x1
                imm10_5 = (instr >> 25) & 0x3F
                imm4_1 = (instr >> 8) & 0xF
                imm11 = (instr >> 7) & 0x1
                imm = (imm12 << 12) | (imm11 << 11) | (imm10_5 << 5) | (imm4_1 << 1)
                imm = sign_extend(imm, 13)
                if funct3 == 0x0 and self.regs[rs1] == self.regs[rs2]:  # BEQ
                    next_pc = (self.pc + imm) & 0xFFFFFFFF
                elif funct3 == 0x1 and self.regs[rs1] != self.regs[rs2]:  # BNE
                    next_pc = (self.pc + imm) & 0xFFFFFFFF

            # ---- U-type LUI (0x37) ----
            elif opcode == 0x37:
                imm = instr & 0xFFFFF000
                self.regs[rd] = imm & 0xFFFFFFFF

            # ---- U-type AUIPC (0x17) ----
            elif opcode == 0x17:
                imm = instr & 0xFFFFF000
                self.regs[rd] = (self.pc + imm) & 0xFFFFFFFF

            # ---- J-type JAL (0x6F) ----
            elif opcode == 0x6F:
                # imm[20|10:1|11|19:12]
                imm20 = (instr >> 31) & 0x1
                imm10_1 = (instr >> 21) & 0x3FF
                imm11 = (instr >> 20) & 0x1
                imm19_12 = (instr >> 12) & 0xFF
                imm = (imm20 << 20) | (imm19_12 << 12) | (imm11 << 11) | (imm10_1 << 1)
                imm = sign_extend(imm, 21)
                self.regs[rd] = (self.pc + 4) & 0xFFFFFFFF
                next_pc = (self.pc + imm) & 0xFFFFFFFF
                # HALT convention used by this sim: JAL x0, 0
                if rd == 0 and imm == 0:
                    print("HALT detected (JAL x0, 0). Stopping.")
                    break

            # ---- I-type JALR (0x67) ----
            elif opcode == 0x67:
                imm12 = (instr >> 20) & 0xFFF
                imm = sign_extend(imm12, 12)
                tmp = (self.regs[rs1] + imm) & 0xFFFFFFFF
                self.regs[rd] = (self.pc + 4) & 0xFFFFFFFF
                next_pc = tmp & 0xFFFFFFFE

            else:
                raise NotImplementedError(f"Unsupported opcode: {opcode:07b}")

            # Update PC and register x0
            self.pc = next_pc & 0xFFFFFFFF
            self.regs[0] = 0

        print("Program halted (or reached step limit).")
        self.dump_registers()

    def dump_registers(self):
        print("\n==== Register Dump ====")
        for i in range(0, 32, 4):
            row = ' '.join([f"x{j:02}={self.regs[j]:08X}" for j in range(i, i+4)])
            print(row)

if __name__ == "__main__":
    # default filename test_base.hex in current directory
    try:
        with open("test_base.hex") as f:
            lines = f.readlines()
    except FileNotFoundError:
        print("test_base.hex not found in current directory.")
        raise
    cpu = CPU()
    cpu.load_prog_hex(lines)
    cpu.run()

# cpu_sim.py
import arithmetic_logic_unit as alu
import i_register as ir
import f_register as fr
import bitops as bop
import utils as ut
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

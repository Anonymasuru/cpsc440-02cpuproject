# memory_interface.py
class Memory:
    def __init__(self, size=1024*1024):
        self.mem = bytearray(size)

    def load_word(self, addr):
        if addr < 0 or addr+4 > len(self.mem):
            raise IndexError("Memory access out of range")
        return int.from_bytes(self.mem[addr:addr+4], "little", signed=False)

    def store_word(self, addr, value):
        if addr < 0 or addr+4 > len(self.mem):
            raise IndexError("Memory access out of range")
        self.mem[addr:addr+4] = (value & 0xFFFFFFFF).to_bytes(4, "little", signed=False)

    def load_prog_hex(self, lines, base_addr=0):
        addr = base_addr
        for line in lines:
            s = line.strip()
            if not s:
                continue
            val = int(s, 16) if not s.startswith(("0x","0X")) else int(s, 16)
            self.store_word(addr, val)
            addr += 4

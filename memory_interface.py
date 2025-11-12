import bitops as bop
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
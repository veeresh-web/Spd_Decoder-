"""JEDEC DDR4 SPD CRC verification."""

SPD_SIZE = 512
POLYNOMIAL = 0x1021   

def crc16(data: bytes) -> int:
    """Calculate CRC-16/XMODEM."""

    crc = 0x0000

    for byte in data:

        crc ^= byte << 8

        for _ in range(8):

            if crc & 0x8000:
                crc = (crc << 1) ^ POLYNOMIAL
            else:
                crc <<= 1

            crc &= 0xFFFF

    return crc 

def verify_crc(
    data: bytes,
    start: int,
    end: int,
    offset: int
) -> dict:
    """Verify a specific CRC block."""

    if not 0 <= start < end <= len(data):
        raise ValueError("Invalid CRC range")

    if not 0 <= offset <= len(data) - 2:
        raise ValueError("Invalid CRC offset")

    calculated = crc16(data[start:end])

    stored = int.from_bytes(
        data[offset:offset + 2],
        byteorder="little" 
    )

    return {
        "stored": stored,
        "calculated": calculated,
        "valid": stored == calculated
    }


def verify_base_crc(spd: bytes) -> dict:

    return verify_crc(spd, 0, 126, 126)


def verify_module_crc(spd: bytes) -> dict:

    return verify_crc(spd, 128, 254, 254)


def check_crc(spd: bytes) -> dict:
    """Verify both DDR4 SPD CRC blocks."""

    if len(spd) != SPD_SIZE:
        raise ValueError(
            "SPD must contain 512 bytes"
        )

    base = verify_base_crc(spd)

    module = verify_module_crc(spd)

    return {
        "base": base,
        "module": module,
        "valid": base["valid"] and module["valid"]
    }

if __name__ == "__main__":

    result = crc16(b"123456789")

    print(f"Calculated CRC: 0x{result:04X}")

    if result == 0x31C3:
        print("CRC SELF TEST: PASS")
    else:
        print("CRC SELF TEST: FAIL")
        raise SystemExit(1)
 
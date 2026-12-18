""" DDR4 SPD synthetic test fixture. """ 

from binascii import crc_hqx

SPD_SIZE = 512

CRC_INITIAL = 0x0000

def sample() -> bytes:
    """Return a fresh 512-byte SPD test image."""

    spd = bytearray(SPD_SIZE)

    fields = {

        0: 0x23,    # 384 bytes used, 512 total

        1: 0x12,    # SPD revision 1.2

        2: 0x0C,    # DDR4 SDRAM

        3: 0x03,    # SO-DIMM

        4: 0x86,    # 16 Gb density and banks

        5: 0x29,    # Row/column addressing

        6: 0x00,    # Monolithic package

        11: 0x03,   # Voltage capabilities

        12: 0x01,   # Single rank, x8

        13: 0x03,   # 64-bit bus, non-ECC

        # Timebase information

        17: 0x00,   # MTB = 125 ps, FTB = 1 ps

        # Synthetic timing information

        18: 5,      # tCKmin = 625 ps

        19: 12,     # tCKmax = 1500 ps

        20: 0x00,   # CAS latency first byte

        21: 0x80,   # CL22 supported

        22: 0x00,   # CAS latency third byte

        23: 0x00,   # Lower CAS latency range

        24: 110,    # tAAmin = 13750 ps

        25: 110,    # tRCDmin = 13750 ps

        26: 110,    # tRPmin = 13750 ps

        # Synthetic module manufacturer ID
        # Micron used as test data only

        320: 0x80,

        321: 0x2C,

        # Manufacturing information

        322: 0x01,  # Test location

        323: 0x26,  # Test year 2026 (BCD)

        324: 0x01,  # Test week 01 (BCD)

        # DRAM manufacturer ID

        350: 0x80,

        351: 0x2C,

        352: 0x00   # Synthetic DRAM stepping
    }

    for offset, value in fields.items():

        spd[offset] = value

    spd[325:329] = bytes([
        0x00,
        0x00,
        0x00,
        0x01
    ])

    part_number = b"DEV-ONLY-TEST"

    spd[329:349] = part_number.ljust(
        20, b" "
    )

    # Module revision

    spd[349] = 0x01

    crc1 = crc_hqx(
        spd[0:126],
        CRC_INITIAL
    )

    spd[126:128] = crc1.to_bytes(
        2,
        byteorder="little"
    )

    crc2 = crc_hqx(
        spd[128:254],
        CRC_INITIAL
    )

    spd[254:256] = crc2.to_bytes(
        2,
        byteorder="little"
    )

    if len(spd) != SPD_SIZE:

        raise ValueError(
            f"Invalid fixture size: {len(spd)}"
        )

    return bytes(spd)

def self_test() -> bool:
    """Verify fixture size and stored CRCs."""

    data = sample()

    # Read stored base CRC

    stored_crc1 = int.from_bytes(
        data[126:128],
        byteorder="little"
    )

    # Read stored module CRC

    stored_crc2 = int.from_bytes(
        data[254:256],
        byteorder="little"
    )

    # Recalculate CRC values

    calculated_crc1 = crc_hqx(
        data[0:126],
        CRC_INITIAL
    )

    calculated_crc2 = crc_hqx(
        data[128:254],
        CRC_INITIAL
    )

    # Verify size and CRC

    size_valid = len(data) == SPD_SIZE

    base_valid = (
        stored_crc1 == calculated_crc1
    )

    module_valid = (
        stored_crc2 == calculated_crc2
    )

    # Display report

    print("=" * 55)

    print("Q TECHNOLOGIES R&D")

    print("DDR4 SPD TEST FIXTURE")

    print("=" * 55)

    print(f"Fixture size        : {len(data)} bytes")

    print(f"Memory type         : 0x{data[2]:02X}")

    print(f"Module type         : 0x{data[3]:02X}")

    print(f"Stored Base CRC     : 0x{stored_crc1:04X}")

    print(f"Calculated Base CRC : 0x{calculated_crc1:04X}")

    print(f"Stored Module CRC   : 0x{stored_crc2:04X}")

    print(f"Calculated Module CRC: 0x{calculated_crc2:04X}")

    print(
        "Size Check          :",
        "PASS" if size_valid else "FAIL"
    )

    print(
        "Base CRC Check      :",
        "PASS" if base_valid else "FAIL"
    )

    print(
        "Module CRC Check    :",
        "PASS" if module_valid else "FAIL"
    )

    passed = (
        size_valid
        and base_valid
        and module_valid
    )

    print("-" * 55)

    print(
        "FIXTURE SELF TEST   :",
        "PASS" if passed else "FAIL"
    )

    print("=" * 55)

    return passed

if __name__ == "__main__":

    if self_test():

        raise SystemExit(0)

    else:

        raise SystemExit(1) 
 
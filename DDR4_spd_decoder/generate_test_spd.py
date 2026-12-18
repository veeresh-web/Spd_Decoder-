"""Generate synthetic DDR4 SPD data for offline software testing only."""

from pathlib import Path
from binascii import crc_hqx

SPD_SIZE = 512

def create_sample_spd():

    # Allocate 512-byte SPD buffer
    spd = bytearray(SPD_SIZE) 

    spd[0] = 0x23     # 384 used, 512 total
    spd[1] = 0x11     # SPD revision 1.1
    spd[2] = 0x0C     # DDR4 SDRAM
    spd[3] = 0x03     # SO-DIMM

    # DRAM density and geometry
    spd[4] = 0x86     # 16 Gbit density
    spd[5] = 0x29     # 17 row, 10 column bits
    spd[6] = 0x00     # Monolithic package

    # Operating voltage
    spd[11] = 0x03    # 1.2V

    # Module organization
    spd[12] = 0x01    # Single rank x8
    spd[13] = 0x03    # 64-bit non-ECC
    spd[14] = 0x00    # No thermal sensor

    spd[17] = 0x00    # MTB 125ps, FTB 1ps

    # tCKAVGmin = 625 ps
    spd[18] = 5

    # tCKAVGmax = 1600 ps
    spd[19] = 13
    spd[124] = 0xE7

    cas_bitmap = sum(
        1 << (cl - 7)
        for cl in (20, 22, 24)
    )

    spd[20:24] = cas_bitmap.to_bytes(
        4, "little"
    )

    # Illustrative test timing values

    spd[24] = 110     # tAA
    spd[25] = 110     # tRCD
    spd[26] = 110     # tRP

    # tRAS = 32000 ps
    # tRC = 45750 ps

    spd[27] = 0x11
    spd[28] = 0x00
    spd[29] = 0x6E

    # Refresh timing

    spd[30:32] = (4400).to_bytes(
        2, "little"
    )

    spd[32:34] = (2800).to_bytes(
        2, "little"
    )

    spd[34:36] = (2080).to_bytes(
        2, "little"
    )

    # tFAW
    spd[36] = 0
    spd[37] = 168

    # tRRD_S, tRRD_L and tCCD_L
    spd[38] = 20
    spd[39] = 40
    spd[40] = 40

    # tWR
    spd[41] = 0
    spd[42] = 120

    # tWTR_S and tWTR_L
    spd[43] = 0
    spd[44] = 20
    spd[45] = 60

    # Example manufacturer ID
    spd[320] = 0x80
    spd[321] = 0x2C

    # Manufacturing location
    spd[322] = 1

    # Manufacturing year and week
    spd[323] = 0x26
    spd[324] = 0x50

    # Serial number
    spd[325:329] = bytes.fromhex(
        "00000001"
    )

    # Part number
    spd[329:349] = (
        b"SYNTHETIC-TEST-ONLY".ljust(20, b" ")
    )

    # Module revision
    spd[349] = 1

    # Example DRAM manufacturer: Micron
    spd[350] = 0x80
    spd[351] = 0x2C

    # DRAM stepping
    spd[352] = 1

    base_crc = crc_hqx(
        spd[0:126], 0
    )

    spd[126:128] = base_crc.to_bytes(
        2, "little"
    )

    module_crc = crc_hqx(
        spd[128:254], 0
    )

    spd[254:256] = module_crc.to_bytes(
        2, "little"
    )

    return bytes(spd)


def verify_spd(spd):

    # Verify binary size

    if len(spd) != SPD_SIZE:

        raise ValueError(
            f"Expected 512 bytes, "
            f"received {len(spd)}"
        )

    # Verify memory type

    if spd[2] != 0x0C:

        raise ValueError(
            "Incorrect DDR4 memory type"
        )

    # Read stored CRC values

    base_crc = int.from_bytes(
        spd[126:128], "little"
    )

    module_crc = int.from_bytes(
        spd[254:256], "little"
    )

    # Verify base CRC

    if base_crc != crc_hqx(
        spd[0:126], 0
    ):

        raise ValueError(
            "Base CRC mismatch"
        )

    # Verify module CRC

    if module_crc != crc_hqx(
        spd[128:254], 0
    ):

        raise ValueError(
            "Module CRC mismatch"
        )

    return base_crc, module_crc


def main():

    input_folder = (
        Path(__file__).resolve().parent / "input"
    )

    input_folder.mkdir(
        parents=True,
        exist_ok=True
    )

    file_path = (
        input_folder / "synthetic_test_spd.bin"
    )

    spd = create_sample_spd()

    verify_spd(spd)

    file_path.write_bytes(spd)

    readback = file_path.read_bytes()

    if readback != spd:

        raise ValueError(
            "File readback mismatch"
        )

    base_crc, module_crc = verify_spd(
        readback
    )

    print("=" * 60)

    print(
        "Q TECHNOLOGIES R&D - "
        "SPD Decoder GENERATOR" 
    )

    print("=" * 60)

    print(f"Output file       : {file_path}")

    print(
        f"Binary size       : "
        f"{len(readback)} bytes - PASS"
    )

    print("DDR4 memory type  : 0x0C - PASS")

    print(
        f"Base CRC          : "
        f"0x{base_crc:04X} - PASS"
    )

    print(
        f"Module CRC        : "
        f"0x{module_crc:04X} - PASS"
    )

    print("File readback     : PASS")

    print("FILE GENERATION   : SUCCESS")

if __name__ == "__main__":

    main()  
  
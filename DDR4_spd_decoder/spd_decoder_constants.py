"""JEDEC DDR4 SPD constants."""

SPD_SIZE = 512
DDR4_TYPE = 0x0C 

# Medium and fine timebase in picoseconds
MTB_PS = 125
FTB_PS = 1 

# Byte 0
BYTES_USED = {
    1: 128,
    2: 256,
    3: 384,
    4: 512
} 

BYTES_TOTAL = {
    1: 256,
    2: 512
}

# Byte 3
MODULE_TYPES = {
    0x01: "RDIMM",
    0x02: "UDIMM",
    0x03: "SO-DIMM",
    0x04: "LRDIMM",
    0x05: "Mini-RDIMM",
    0x06: "Mini-UDIMM",
    0x08: "72-bit SO-RDIMM",
    0x09: "72-bit SO-UDIMM",
    0x0C: "16-bit SO-DIMM",
    0x0D: "32-bit SO-DIMM"
}

# Byte 4: SDRAM density in Mibit
DRAM_DENSITY = {
    0: 256,
    1: 512,
    2: 1024,
    3: 2048,
    4: 4096,
    5: 8192,
    6: 16384,
    7: 32768,
    8: 12288,
    9: 24576
}

# Bank address bits
BANK_ADDRESS = {
    0: 2,
    1: 3
}

# Bank group address bits
BANK_GROUP = {
    0: 0,
    1: 1,
    2: 2
}

# Byte 5
ROW_ADDRESS = {
    0: 12,
    1: 13,
    2: 14,
    3: 15,
    4: 16,
    5: 17,
    6: 18
}

COLUMN_ADDRESS = {
    0: 9,
    1: 10,
    2: 11,
    3: 12
}

# Byte 12
DEVICE_WIDTH = {
    0: 4,
    1: 8,
    2: 16,
    3: 32
}

# Byte 13
BUS_WIDTH = {
    0: 8,
    1: 16,
    2: 32,
    3: 64
}

BUS_EXTENSION = {
    0: 0,
    1: 8
}

# CRC byte locations
# END values are exclusive.

BASE_CRC_START = 0
BASE_CRC_END = 126
BASE_CRC_OFFSET = 126

MODULE_CRC_START = 128
MODULE_CRC_END = 254
MODULE_CRC_OFFSET = 254

# Selected JEDEC manufacturer IDs
MANUFACTURERS = {
    (0, 0x2C): "Micron Technology", 
    (0, 0x4E): "Samsung",
    (0, 0x2D): "SK hynix"
}

# Q Technologies DDR4 project target
TARGET_CONFIG = {
    "module_type": "SO-DIMM",
    "density_mbit": 16384,
    "device_width": 8,
    "ranks": 1,
    "bus_width": 64,
    "bus_extension": 0,
    "capacity_gib": 16,
    "speed_mts": 3200
}


def self_test():
    """Verify basic DDR4 SPD constants."""

    checks = {
        "SPD Size": SPD_SIZE == 512,

        "DDR4 Type": DDR4_TYPE == 0x0C,

        "Medium Timebase": MTB_PS == 125,

        "Fine Timebase": FTB_PS == 1,

        "Bytes Used": BYTES_USED[3] == 384,

        "Total SPD Bytes": BYTES_TOTAL[2] == 512,

        "Module Type": MODULE_TYPES[3] == "SO-DIMM",

        "DRAM Density": DRAM_DENSITY[6] == 16384,

        "Bank Address": BANK_ADDRESS[0] == 2,

        "Bank Group": BANK_GROUP[2] == 2,

        "Row Address": ROW_ADDRESS[5] == 17,

        "Column Address": COLUMN_ADDRESS[1] == 10,

        "Device Width": DEVICE_WIDTH[1] == 8,

        "Bus Width": BUS_WIDTH[3] == 64,

        "Bus Extension": BUS_EXTENSION[0] == 0,

        "Base CRC Range": (
            BASE_CRC_START == 0
            and BASE_CRC_END == BASE_CRC_OFFSET == 126
        ),

        "Module CRC Range": (
            MODULE_CRC_START == 128
            and MODULE_CRC_END == MODULE_CRC_OFFSET == 254
        ),

        "Micron Manufacturer": (
            MANUFACTURERS[(0, 0x2C)]
            == "Micron Technology"
        ),

        "Samsung Manufacturer": (
            MANUFACTURERS[(0, 0x4E)]
            == "Samsung"
        ),

        "SK hynix Manufacturer": (
            MANUFACTURERS[(0, 0x2D)]
            == "SK hynix"
        ),

        "Target Capacity": (
            TARGET_CONFIG["capacity_gib"] == 16
        ),

        "Target Speed": (
            TARGET_CONFIG["speed_mts"] == 3200
        )
    }

    print("=" * 50)
    print("DDR4 SPD CONSTANTS VERIFICATION")
    print("=" * 50)

    passed = 0
    failed = 0

    for name, result in checks.items():

        if result:
            print(f"{name:<30}: PASS")
            passed += 1

        else:
            print(f"{name:<30}: FAIL")
            failed += 1

    print("=" * 50)
    print("Total Checks :", len(checks))
    print("Passed       :", passed)
    print("Failed       :", failed)

    if failed == 0:
        print("OVERALL RESULT: PASS")
    else:
        print("OVERALL RESULT: FAIL")
        raise SystemExit(1)

def display_configuration():
    """Display DDR4 target module information."""

    print("\nDDR4 TARGET CONFIGURATION")
    print("=" * 50)

    for name, value in TARGET_CONFIG.items():
        print(f"{name:<25}: {value}")

    print("=" * 50)

if __name__ == "__main__":
    self_test()
    display_configuration()
 
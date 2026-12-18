"""JEDEC DDR4 SPD Decoder """

import argparse
import csv

from pathlib import Path

from spd_decoder_constants import (
    SPD_SIZE,
    DDR4_TYPE,
    MTB_PS,
    FTB_PS,
    BYTES_USED,
    BYTES_TOTAL,
    MODULE_TYPES,
    DRAM_DENSITY,
    BANK_ADDRESS,
    BANK_GROUP,
    ROW_ADDRESS,
    COLUMN_ADDRESS,
    DEVICE_WIDTH,
    BUS_WIDTH,
    BUS_EXTENSION,
    BASE_CRC_START,
    BASE_CRC_END,
    BASE_CRC_OFFSET,
    MODULE_CRC_START,
    MODULE_CRC_END,
    MODULE_CRC_OFFSET
)

from spd_decoder_crc import verify_crc
from spd_decoder_jep106 import decode_manufacturer

def signed_byte(value: int) -> int:
    """Convert an unsigned byte to a signed byte."""

    if not isinstance(value, int):
        raise TypeError("Byte must be an integer")

    if not 0 <= value <= 255:
        raise ValueError("Byte must be between 0 and 255")

    return value - 256 if value & 0x80 else value

def decode_bcd(value: int):
    """Decode Binary Coded Decimal."""

    if not isinstance(value, int):
        raise TypeError("BCD must be an integer")

    if not 0 <= value <= 255:
        raise ValueError("BCD must be between 0 and 255")

    upper = (value >> 4) & 0x0F
    lower = value & 0x0F

    if upper > 9 or lower > 9:
        return None

    return upper * 10 + lower

def decode_spd(spd: bytes) -> dict:
    """Decode a complete 512-byte DDR4 SPD image."""

    if not isinstance(spd, (bytes, bytearray)):
        raise TypeError(
            "SPD input must be bytes or bytearray"
        )

    if len(spd) != SPD_SIZE:
        raise ValueError(
            f"Expected {SPD_SIZE} bytes, "
            f"received {len(spd)} bytes"
        )

    if spd[2] != DDR4_TYPE:
        raise ValueError(
            f"Not DDR4 SPD: 0x{spd[2]:02X}"
        )

    spd = bytes(spd)

    result = {}

    result["byte_0"] = spd[0]

    result["bytes_used"] = BYTES_USED.get(
        spd[0] & 0x0F
    )

    result["bytes_total"] = BYTES_TOTAL.get(
        (spd[0] >> 4) & 0x07
    )

    major = (spd[1] >> 4) & 0x0F
    minor = spd[1] & 0x0F

    result["spd_revision"] = f"{major}.{minor}"

    result["major_revision"] = major
    result["minor_revision"] = minor

    result["memory_type"] = "DDR4 SDRAM"

    result["module_type"] = MODULE_TYPES.get(
        spd[3] & 0x0F,
        "Unknown"
    )

    result["hybrid_module"] = bool(
        spd[3] & 0x80
    )

    result["hybrid_media_code"] = (
        (spd[3] >> 4) & 0x07
    )

    density = DRAM_DENSITY.get(
        spd[4] & 0x0F
    )

    result["density_mbit"] = density

    result["bank_address_bits"] = (
        BANK_ADDRESS.get(
            (spd[4] >> 4) & 0x03
        )
    )

    result["bank_group_bits"] = (
        BANK_GROUP.get(
            (spd[4] >> 6) & 0x03
        )
    )

    result["row_address_bits"] = (
        ROW_ADDRESS.get(
            (spd[5] >> 3) & 0x07
        )
    )

    result["column_address_bits"] = (
        COLUMN_ADDRESS.get(
            spd[5] & 0x07
        )
    )

    monolithic = not bool(spd[6] & 0x80)

    result["monolithic"] = monolithic

    result["package_type"] = (
        "Monolithic"
        if monolithic
        else "Non-monolithic"
    )

    result["die_count"] = (
        1 if monolithic
        else ((spd[6] >> 4) & 0x07) + 1
    )

    result["signal_loading_code"] = (
        spd[6] & 0x03
    )

    result["activate_window_code"] = (
        (spd[7] >> 4) & 0x03
    )

    result["maximum_activate_count_code"] = (
        spd[7] & 0x0F
    )

    result["byte_8_raw"] = spd[8]

    result["post_package_repair_code"] = (
        (spd[9] >> 6) & 0x03
    )

    result["soft_ppr_supported"] = bool(
        spd[9] & 0x20
    )

    result["secondary_package_raw"] = spd[10]

    result["voltage_1v2_operable"] = bool(
        spd[11] & 0x01
    )

    result["voltage_1v2_endurant"] = bool(
        spd[11] & 0x02
    )

    device_width = DEVICE_WIDTH.get(
        spd[12] & 0x07
    )

    ranks = ((spd[12] >> 3) & 0x07) + 1

    result["device_width"] = device_width

    result["ranks"] = ranks

    result["asymmetric_ranks"] = bool(
        spd[12] & 0x40
    )

    result["organization"] = (
        f"{ranks}Rx{device_width}"
        if device_width is not None
        else "Unknown"
    )

    bus_width = BUS_WIDTH.get(
        spd[13] & 0x07
    )

    extension = BUS_EXTENSION.get(
        (spd[13] >> 3) & 0x03
    )

    result["bus_width"] = bus_width

    result["bus_extension"] = extension

    result["ecc"] = (
        "ECC-capable bus"
        if extension == 8
        else "Non-ECC"
        if extension == 0
        else "Unknown"
    )

    result["thermal_sensor"] = bool(
        spd[14] & 0x80
    )

    result["extended_module_type_code"] = (
        spd[15] & 0x0F
    )

    result["byte_16_raw"] = spd[16]

    result["devices_per_rank"] = None
    result["capacity_mib"] = None
    result["capacity_gib"] = None

    if (
        density is not None
        and density > 0
        and device_width is not None
        and device_width > 0
        and bus_width is not None
        and bus_width > 0
        and bus_width % device_width == 0
        and monolithic
        and not result["asymmetric_ranks"]
    ):

        devices = bus_width // device_width

        capacity_mib = (
            density * devices * ranks
        ) // 8

        result["devices_per_rank"] = devices

        result["capacity_mib"] = capacity_mib

        result["capacity_gib"] = (
            capacity_mib / 1024
        )

    result["timebase_valid"] = spd[17] == 0

    result["mtb_ps"] = MTB_PS

    result["ftb_ps"] = FTB_PS

    def timing(mtb_index, ftb_index):

        return (
            spd[mtb_index] * MTB_PS
            + signed_byte(
                spd[ftb_index]
            ) * FTB_PS
        )

    timings = {}

    timings["tCKAVGmin"] = timing(18, 125)

    timings["tCKAVGmax"] = timing(19, 124)

    tck = timings["tCKAVGmin"]

    result["speed_mts"] = (
        round(2_000_000 / tck)
        if tck > 0 and result["timebase_valid"]
        else None
    )

    bitmap = int.from_bytes(
        spd[20:24],
        byteorder="little"
    )

    start_cl = (
        23 if spd[23] & 0x80 else 7
    )

    result["cas_latencies"] = [
        start_cl + bit
        for bit in range(30)
        if bitmap & (1 << bit)
    ]

    result["cas_reserved_bit"] = bool(
        spd[23] & 0x40
    )

    timings["tAA"] = timing(24, 123)

    timings["tRCD"] = timing(25, 122)

    timings["tRP"] = timing(26, 121)

    tras = (
        ((spd[27] & 0x0F) << 8)
        | spd[28]
    )

    trc = (
        ((spd[27] & 0xF0) << 4)
        | spd[29]
    )

    timings["tRAS"] = tras * MTB_PS

    timings["tRC"] = (
        trc * MTB_PS
        + signed_byte(spd[120]) * FTB_PS
    )

    timings["tRFC1"] = (
        int.from_bytes(
            spd[30:32], "little"
        ) * MTB_PS
    )

    timings["tRFC2"] = (
        int.from_bytes(
            spd[32:34], "little"
        ) * MTB_PS
    )

    timings["tRFC4"] = (
        int.from_bytes(
            spd[34:36], "little"
        ) * MTB_PS
    )

    tfaw = (
        ((spd[36] & 0x0F) << 8)
        | spd[37]
    )

    timings["tFAW"] = tfaw * MTB_PS

    timings["tRRD_S"] = timing(38, 119)

    timings["tRRD_L"] = timing(39, 118)

    timings["tCCD_L"] = timing(40, 117)

    if major == 1 and minor >= 1:

        twr = (
            ((spd[41] & 0x0F) << 8)
            | spd[42]
        )

        twtr_s = (
            ((spd[43] & 0x0F) << 8)
            | spd[44]
        )

        twtr_l = (
            ((spd[43] & 0xF0) << 4)
            | spd[45]
        )

        timings["tWR"] = twr * MTB_PS

        timings["tWTR_S"] = (
            twtr_s * MTB_PS
        )

        timings["tWTR_L"] = (
            twtr_l * MTB_PS
        )

    result["timings_ps"] = timings

    result["reserved_46_59"] = (
        spd[46:60].hex().upper()
    )

    dq_names = (
        [
            f"DQ{i}-{i + 3}"
            for i in range(0, 32, 4)
        ]
        + ["CB0-3", "CB4-7"]
        + [
            f"DQ{i}-{i + 3}"
            for i in range(32, 64, 4)
        ]
    )

    result["dq_mapping"] = [

        {
            "offset": offset,
            "connector": name,
            "raw": spd[offset],

            "permutation_code": (
                spd[offset] & 0x1F
            ),

            "upper_nibble": bool(
                spd[offset] & 0x20
            ),

            "rank_map_code": (
                spd[offset] >> 6
            )
        }

        for offset, name in enumerate(
            dq_names, 60
        )
    ]

    result["reserved_78_116"] = (
        spd[78:117].hex().upper()
    )

    fine_names = [
        "tCCD_L",
        "tRRD_L",
        "tRRD_S",
        "tRC",
        "tRP",
        "tRCD",
        "tAA",
        "tCKAVGmax",
        "tCKAVGmin"
    ]

    result["fine_offsets_ps"] = {

        name: signed_byte(
            spd[offset]
        ) * FTB_PS

        for offset, name in enumerate(
            fine_names, 117
        )
    }

    result["base_crc"] = verify_crc(
        spd,
        BASE_CRC_START,
        BASE_CRC_END,
        BASE_CRC_OFFSET
    )

    result["module_specific"] = None

    unbuffered = (
        (spd[3] & 0x0F)
        in (2, 3, 6, 9, 12, 13)
    )

    if (
        unbuffered
        and result["bytes_used"] is not None
        and result["bytes_used"] >= 256
    ):

        result["module_specific"] = {

            "height_code": (
                spd[128] & 0x1F
            ),

            "raw_card_extension_code": (
                spd[128] >> 5
            ),

            "front_thickness_code": (
                spd[129] & 0x0F
            ),

            "back_thickness_code": (
                spd[129] >> 4
            ),

            "raw_card_code": (
                spd[130] & 0x1F
            ),

            "raw_card_revision_code": (
                (spd[130] >> 5) & 0x03
            ),

            "raw_card_family_extension": bool(
                spd[130] & 0x80
            ),

            "rank1_address_mirrored": bool(
                spd[131] & 0x01
            )
        }

    result["module_area_132_191"] = (
        spd[132:192].hex().upper()
    )

    result["hybrid_module_area"] = (
        spd[192:254].hex().upper()
    )

    result["module_crc"] = verify_crc(
        spd,
        MODULE_CRC_START,
        MODULE_CRC_END,
        MODULE_CRC_OFFSET
    )

    result["extended_function_area"] = (
        spd[256:320].hex().upper()
    )

    result["module_manufacturer"] = (
        decode_manufacturer(
            spd[320],
            spd[321]
        )
    )

    result["manufacturing_location"] = spd[322]

    year = decode_bcd(spd[323])

    result["manufacturing_year"] = (
        2000 + year
        if year is not None
        else None
    )

    result["manufacturing_week"] = (
        decode_bcd(spd[324])
    )

    result["serial_number"] = (
        spd[325:329].hex().upper()
    )

    result["part_number"] = (
        spd[329:349]
        .decode("ascii", errors="replace")
        .rstrip(" \x00")
    )

    result["module_revision"] = spd[349]

    result["dram_manufacturer"] = (
        decode_manufacturer(
            spd[350],
            spd[351]
        )
    )

    result["dram_stepping"] = spd[352]

    result["manufacturer_specific_hex"] = (
        spd[353:382].hex().upper()
    )

    result["reserved_382_383"] = (
        spd[382:384].hex().upper()
    )

    result["end_user_hex"] = (
        spd[384:512].hex().upper()
    )

    result["byte_dump"] = [

        {
            "offset": index,
            "hex": f"0x{value:02X}",
            "binary": f"{value:08b}",
            "decimal": value
        }

        for index, value in enumerate(spd)
    ]

    # Add JEDEC field descriptions

    extend_byte_map(spd, result)

    return result

def extend_byte_map(spd, result):
    """Classify all SPD byte addresses."""

    fields = {}

    def put(offset, name, category="defined"):

        fields[offset] = (
            name,
            category
        )

    def span(start, end, name, category):

        for offset in range(start, end + 1):

            put(offset, name, category)

    base_names = [

        "SPD size",
        "SPD revision",
        "Memory technology",
        "Module type",
        "Density and banks",
        "Row and column addressing",
        "Primary SDRAM package",
        "Activate limits",
        "Reserved thermal options",
        "Repair features",
        "Secondary SDRAM package",
        "Voltage support",
        "Module organization",
        "Bus width",
        "Thermal sensor",
        "Extended module type",
        "Reserved",
        "Timebase",

        "tCKAVGmin MTB",
        "tCKAVGmax MTB",

        "CAS bitmap 0",
        "CAS bitmap 1",
        "CAS bitmap 2",
        "CAS bitmap 3 and range",

        "tAA MTB",
        "tRCD MTB",
        "tRP MTB",

        "tRAS and tRC high bits",
        "tRAS low byte",
        "tRC low byte",

        "tRFC1 low byte",
        "tRFC1 high byte",

        "tRFC2 low byte",
        "tRFC2 high byte",

        "tRFC4 low byte",
        "tRFC4 high byte",

        "tFAW high bits",
        "tFAW low byte",

        "tRRD_S MTB",
        "tRRD_L MTB",
        "tCCD_L MTB",

        "tWR high bits",
        "tWR low byte",

        "tWTR high bits",
        "tWTR_S low byte",
        "tWTR_L low byte"
    ]

    for offset, name in enumerate(base_names):

        category = (
            "reserved"
            if offset in (8, 16)
            else "defined"
        )

        put(offset, name, category)

    # Byte 46-59

    span(
        46, 59,
        "Reserved base configuration",
        "reserved"
    )

    # Byte 60-77

    for mapping in result["dq_mapping"]:

        put(
            mapping["offset"],
            "Connector mapping "
            + mapping["connector"]
        )

    # Byte 78-116

    span(
        78, 116,
        "Reserved base configuration",
        "reserved"
    )

    # Byte 117-125

    for offset, name in enumerate(
        result["fine_offsets_ps"], 117
    ):

        put(
            offset,
            name + " fine timing offset"
        )

    # Byte 126-127

    put(126, "Base CRC LSB")
    put(127, "Base CRC MSB")

    # Byte 128-191

    unbuffered = (
        (spd[3] & 0x0F)
        in (2, 3, 6, 9, 12, 13)
    )

    if unbuffered:

        put(
            128,
            "Module height and raw card extension"
        )

        put(
            129,
            "Module thickness"
        )

        put(
            130,
            "Reference raw card"
        )

        put(
            131,
            "Rank 1 address mapping"
        )

        span(
            132, 191,
            "Reserved unbuffered module area",
            "reserved"
        )

    else:

        span(
            128, 191,
            "Other module type overlay",
            "unsupported"
        )

    # Byte 192-253

    hybrid = result["hybrid_module"]

    span(
        192, 253,

        "Hybrid module area"
        if hybrid
        else "Unused hybrid module area",

        "unsupported"
        if hybrid
        else "reserved"
    )

    # Byte 254-255

    put(254, "Module CRC LSB")

    put(255, "Module CRC MSB")

    # Byte 256-319

    span(
        256, 319,

        "Extended hybrid functions"
        if hybrid
        else "Unused extended functions",

        "unsupported"
        if hybrid
        else "reserved"
    )

    # Byte 320-324

    put(320, "Module manufacturer ID LSB")

    put(321, "Module manufacturer ID MSB")

    put(322, "Manufacturing location")

    put(323, "Manufacturing year BCD")

    put(324, "Manufacturing week BCD")

    # Byte 325-328

    span(
        325, 328,
        "Module serial number",
        "defined"
    )

    # Byte 329-348

    span(
        329, 348,
        "ASCII module part number",
        "defined"
    )

    # Byte 349-352

    put(349, "Module revision")

    put(350, "DRAM manufacturer ID LSB")

    put(351, "DRAM manufacturer ID MSB")

    put(352, "DRAM stepping")

    # Byte 353-381

    span(
        353, 381,
        "Manufacturer specific data",
        "proprietary"
    )

    # Byte 382-383

    span(
        382, 383,
        "Reserved manufacturing data",
        "reserved"
    )

    # Byte 384-511

    span(
        384, 511,
        "End user data",
        "user"
    )

    # ------------------------------------------
    # VERIFY ALL 512 OFFSETS ARE AVAILABLE
    # ------------------------------------------

    if set(fields) != set(range(512)):

        raise RuntimeError(
            "Incomplete SPD byte address map"
        )

    used = result["bytes_used"]

    for entry in result["byte_dump"]:

        offset = entry["offset"]

        name, category = fields[offset]

        entry["field"] = name

        entry["category"] = category

        entry["block"] = offset // 128

        entry["declared_used"] = (
            offset < used
            if used is not None
            else None
        )

    # ------------------------------------------
    # RESERVED BYTE INSPECTION
    # ------------------------------------------

    result["reserved_nonzero_offsets"] = [

        offset

        for offset, (_, category)
        in fields.items()

        if (
            category == "reserved"
            and spd[offset] != 0
            and used is not None
            and offset < used
        )
    ]

    result["byte_map_count"] = len(fields)


# ==============================================
# 5. CSV FILE GENERATION
# ==============================================

def save_byte_map_csv(result, output_path):
    """Save complete 512-byte data to CSV."""

    output_path = Path(output_path)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    fieldnames = [
        "offset",
        "hex",
        "binary",
        "decimal",
        "field",
        "category",
        "block",
        "declared_used"
    ]

    with output_path.open(
        "w",
        newline="",
        encoding="utf-8"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=fieldnames
        )

        writer.writeheader()

        writer.writerows(
            result["byte_dump"]
        )

    return output_path

def display_result(result):

    print("=" * 65)

    print("Q TECHNOLOGIES R&D")

    print("DDR4 SPD DECODER - BYTE 0 TO BYTE 511")

    print("=" * 65)

    print("\nGENERAL INFORMATION")

    print("-" * 65)

    fields = [

        ("SPD Bytes Used", "bytes_used"),

        ("Total SPD Bytes", "bytes_total"),

        ("SPD Revision", "spd_revision"),

        ("Memory Type", "memory_type"),

        ("Module Type", "module_type"),

        ("DRAM Density Mibit", "density_mbit"),

        ("Row Address Bits", "row_address_bits"),

        (
            "Column Address Bits",
            "column_address_bits"
        ),

        (
            "Bank Address Bits",
            "bank_address_bits"
        ),

        (
            "Bank Group Bits",
            "bank_group_bits"
        ),

        ("Device Width", "device_width"),

        ("Rank Count", "ranks"),

        ("Organization", "organization"),

        ("Primary Bus Width", "bus_width"),

        ("Bus Extension", "bus_extension"),

        ("ECC Status", "ecc"),

        (
            "Devices Per Rank",
            "devices_per_rank"
        ),

        ("Capacity GiB", "capacity_gib"),

        ("Speed MT/s", "speed_mts"),

        ("CAS Latencies", "cas_latencies")
    ]

    for label, key in fields:

        print(
            f"{label:<30}: {result.get(key)}"
        )

    print("\nTIMING PARAMETERS")

    print("-" * 65)

    for name, value in (
        result["timings_ps"].items()
    ):

        print(
            f"{name:<15}: "
            f"{value:>8} ps "
            f"({value / 1000:.3f} ns)"
        )

    print("\nMANUFACTURING INFORMATION")

    print("-" * 65)

    for label, key in (

        (
            "Module Manufacturer",
            "module_manufacturer"
        ),

        (
            "DRAM Manufacturer",
            "dram_manufacturer"
        ),

        (
            "Manufacturing Year",
            "manufacturing_year"
        ),

        (
            "Manufacturing Week",
            "manufacturing_week"
        ),

        ("Serial Number", "serial_number"),

        ("Part Number", "part_number")
    ):

        value = result.get(key)

        if isinstance(value, dict):

            value = value.get("name", value)

        print(f"{label:<30}: {value}")

    print("\nCRC VERIFICATION")

    print("-" * 65)

    for key, label in (

        ("base_crc", "Base CRC"),

        ("module_crc", "Module CRC")
    ):

        crc = result[key]

        status = (
            "PASS"
            if crc["valid"]
            else "FAIL"
        )

        print(f"{label:<30}: {status}")

    print("\nBYTE MAP VERIFICATION")

    print("-" * 65)

    print(
        f"Total Decoded Byte Records : "
        f"{result['byte_map_count']}"
    )

    print(
        "Reserved Nonzero Offsets   :",
        result["reserved_nonzero_offsets"]
    )

    print("=" * 65)


# ==============================================
# 7. MAIN EXECUTION FUNCTION
# ==============================================

def main():

    parser = argparse.ArgumentParser(
        description="DDR4 SPD 512-byte decoder"
    )

    parser.add_argument(
        "spd_file",
        type=Path,
        nargs="?",
        default=(
            Path(__file__).resolve().parent
            / "input"
            / "synthetic_test_spd.bin"
        ),
        help="512-byte SPD binary file"
    )

    parser.add_argument(
        "--csv",
        type=Path,
        default=(
            Path(__file__).resolve().parent
            / "output"
            / "spd_byte_map.csv"
        ),
        help="Output CSV filename"
    )

    parser.add_argument(
        "--dump",
        action="store_true",
        help="Display every SPD byte"
    )

    args = parser.parse_args()

    try:

        # Read input binary

        spd = args.spd_file.read_bytes()

        # Decode 512-byte SPD

        result = decode_spd(spd)

        # Display decoded values

        display_result(result)

        # Save complete CSV

        output_file = save_byte_map_csv(
            result,
            args.csv
        )

        # Optional complete terminal byte dump

        if args.dump:

            print("\nCOMPLETE BYTE DUMP")

            print("-" * 65)

            print(
                f"{'Offset':<8}"
                f"{'HEX':<8}"
                f"{'Binary':<12}"
                f"{'Decimal':<10}"
                f"Field"
            )

            print("-" * 65)

            for row in result["byte_dump"]:

                print(
                    f"{row['offset']:<8}"
                    f"{row['hex']:<8}"
                    f"{row['binary']:<12}"
                    f"{row['decimal']:<10}"
                    f"{row['field']}"
                )

        # CRC and byte-map result only

        checks_passed = (

            result["base_crc"]["valid"]

            and result["module_crc"]["valid"]

            and result["byte_map_count"] == 512
        )

        status = (
            "PASS"
            if checks_passed
            else "FAIL"
        )

        print("\nCSV OUTPUT")

        print("-" * 65)

        print(f"CSV File: {output_file}")

        print(
            f"Data Rows: "
            f"{len(result['byte_dump'])}"
        )

        print(
            f"CRC / BYTE MAP RESULT: {status}"
        )

        print(
            "Use main_spd_decoder.py for "
            "complete target validation."
        )

        return 0 if checks_passed else 1

    except (
        OSError,
        ValueError,
        TypeError,
        RuntimeError,
        KeyError
    ) as error:

        print(f"ERROR: {error}")

        print("DECODER EXECUTION: FAIL")

        return 1

if __name__ == "__main__":

    raise SystemExit(main())  

"""DDR4 SPD human-readable report."""

from pathlib import Path  

def generate_report(
    result: dict,
    validation: dict,
    include_dump: bool = False
) -> str:

    lines = []

    lines.append("=" * 65) 

    lines.append("Q TECHNOLOGIES R&D")

    lines.append("DDR4 SPD DECODER REPORT")

    lines.append("CONFIDENTIAL - INTERNAL USE ONLY")

    lines.append("=" * 65)

    # General information

    lines.append("\nGENERAL INFORMATION")

    fields = (
        ("SPD Revision", "spd_revision"),
        ("SPD Bytes Used", "bytes_used"),
        ("SPD Total Bytes", "bytes_total"),
        ("Memory Type", "memory_type"),
        ("Module Type", "module_type"),
        ("DRAM Density Mbit", "density_mbit"),
        ("Device Width", "device_width"),
        ("Ranks", "ranks"),
        ("Organization", "organization"),
        ("Primary Bus Width", "bus_width"),
        ("Bus Extension", "bus_extension"),
        ("Devices per Rank", "devices_per_rank"),
        ("Capacity MiB", "capacity_mib"),
        ("Capacity GiB", "capacity_gib"),
        ("ECC", "ecc"),
        ("Package Type", "package_type"),
        ("Row Address Bits", "row_address_bits"),
        ("Column Address Bits", "column_address_bits"),
        ("Bank Address Bits", "bank_address_bits"),
        ("Bank Group Bits", "bank_group_bits"),
        ("Thermal Sensor", "thermal_sensor"),
        ("MTB ps", "mtb_ps"),
        ("FTB ps", "ftb_ps"),
        ("Speed MT/s", "speed_mts")
    )

    for label, key in fields:

        lines.append(
            f"{label:<24}: {result[key]}"
        )

    # Timing information

    lines.append("\nTIMING INFORMATION")

    lines.append(
        f"CAS Latencies: {result['cas_latencies']}"
    )

    for name, value in result["timings_ps"].items():

        lines.append(
            f"{name:<18}: "
            f"{value:>8} ps "
            f"({value / 1000:.3f} ns)"
        )

    # Manufacturer information

    lines.append("\nMANUFACTURING INFORMATION")

    if result["bytes_used"] in (384, 512):

        for field in (
            "module_manufacturer",
            "dram_manufacturer"
        ):

            manufacturer = result[field]

            lines.append(
                f"{field}: {manufacturer['name']}"
            )

            lines.append(
                f"Raw ID: {manufacturer['raw_id']}"
            )

            lines.append(
                "Parity: "
                + (
                    "PASS"
                    if manufacturer["parity_valid"]
                    else "FAIL"
                )
            )

        lines.append(
            f"Part Number: {result['part_number']}"
        )

        lines.append(
            f"Serial Number: {result['serial_number']}"
        )

        lines.append(
            f"Manufacturing Year: "
            f"{result['manufacturing_year']}"
        )

        lines.append(
            f"Manufacturing Week: "
            f"{result['manufacturing_week']}"
        )

        lines.append(
            f"Location: {result['manufacturing_location']}"
        )

        lines.append(
            f"Module Revision: {result['module_revision']}"
        )

        lines.append(
            f"DRAM Stepping: {result['dram_stepping']}"
        )

    else:

        lines.append(
            "Manufacturing information unavailable"
        )

    # CRC verification

    lines.append("\nCRC VERIFICATION")

    for field in ("base_crc", "module_crc"):

        if (
            field == "module_crc"
            and result["bytes_used"] == 128
        ):

            lines.append(
                "Module CRC: NOT APPLICABLE"
            )

            continue

        crc = result[field]

        lines.append(f"\n{field.upper()}")

        lines.append(
            f"Stored CRC: 0x{crc['stored']:04X}" 
        )

        lines.append(
            f"Calculated CRC: "
            f"0x{crc['calculated']:04X}"
        )

        lines.append(
            "CRC Status: "
            + ("PASS" if crc["valid"] else "FAIL")
        )

    # Validation report

    lines.append("\nVALIDATION REPORT")

    for error in validation["errors"]:

        lines.append(f"[ERROR] {error}")

    for warning in validation["warnings"]:

        lines.append(f"[WARNING] {warning}")

    for error in validation["target_errors"]:

        lines.append(f"[TARGET MISMATCH] {error}")

    lines.append(
        f"\nSPD Status: {validation['status']}"
    )

    lines.append(
        f"Target Status: {validation['target_status']}"
    )

    lines.append(
        f"Total Errors: {validation['error_count']}"
    )

    lines.append(
        f"Total Warnings: {validation['warning_count']}"
    )

    # Complete byte inspection

    if include_dump:

        lines.append("\n512-BYTE SPD INSPECTION")

        lines.append(
            "OFFSET  HEX    BINARY    DECIMAL"
        )

        for byte in result["byte_dump"]:

            lines.append(
                f"{byte['offset']:03d}     "
                f"{byte['hex']}   "
                f"{byte['binary']}  "
                f"{byte['decimal']:3d}"
            )

    lines.append("\n" + "=" * 65)

    return "\n".join(lines)    

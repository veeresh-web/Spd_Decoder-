"""DDR4 SPD validation.""" 

from spd_decoder_constants import TARGET_CONFIG

def validate_spd(result: dict) -> dict:  

    errors = []
    warnings = []
    target_errors = []

    # Validate SPD size

    if result["bytes_total"] != 512:

        errors.append("Invalid SPD total size")

    if result["bytes_used"] not in (
        128, 256, 384, 512
    ):

        errors.append("Invalid SPD bytes-used code")

    if result["byte_0"] & 0x80:

        errors.append("Reserved Byte 0 bit is set")

    if result["major_revision"] != 1:

        errors.append("Unsupported SPD revision")

    if result["module_type"] == "Unknown":

        errors.append("Invalid module type")

    # Validate organization

    required_fields = (
        "density_mbit",
        "device_width",
        "bus_width",
        "bus_extension",
        "bank_address_bits",
        "bank_group_bits",
        "row_address_bits",
        "column_address_bits"
    )

    for field in required_fields:

        if result[field] is None:

            errors.append(
                f"Invalid SPD field: {field}"
            )

    if result["capacity_gib"] is None:

        errors.append(
            "Invalid or unsupported module capacity"
        )

    if result["hybrid_module"]:

        errors.append(
            "Hybrid module decoding not supported"
        )

    if not result["voltage_1v2_operable"]:

        errors.append(
            "DDR4 1.2V operability not declared"
        )

    # Geometry validation

    density = result["density_mbit"]

    geometry = (
        "row_address_bits",
        "column_address_bits",
        "bank_address_bits",
        "bank_group_bits",
        "device_width"
    )

    if (
        density is not None
        and density > 0
        and (density & (density - 1)) == 0
        and result["monolithic"]
        and all(
            result[field] is not None
            for field in geometry
        )
    ):

        address_bits = (
            result["row_address_bits"]
            + result["column_address_bits"]
            + result["bank_address_bits"]
            + result["bank_group_bits"]
        )

        calculated_density = (
            (1 << address_bits)
            * result["device_width"]
        )

        if calculated_density != density * 1048576:

            errors.append(
                "DRAM density and geometry mismatch"
            )

    # CRC verification

    if not result["base_crc"]["valid"]:

        errors.append("Base CRC verification failed")

    if result["bytes_used"] in (256, 384, 512):

        if not result["module_crc"]["valid"]:

            errors.append(
                "Module CRC verification failed"
            )

    # Timing verification

    if not result["timebase_valid"]:

        errors.append("Invalid DDR4 timebase")

    if result["speed_mts"] is None:

        errors.append("Invalid memory speed")

    if not result["cas_latencies"]:

        errors.append("CAS latency bitmap is empty")

    if result["cas_reserved_bit"]:

        errors.append("Reserved CAS bit is set")

    timings = result["timings_ps"]

    optional_timings = (
        "tWR",
        "tWTR_S",
        "tWTR_L"
    )

    for name, value in timings.items():

        if value <= 0:

            if name in optional_timings:

                warnings.append(
                    f"Timing not declared: {name}"
                )

            else:

                errors.append(
                    f"Invalid timing: {name}"
                )

    if timings["tCKAVGmax"] < timings["tCKAVGmin"]:

        errors.append("Invalid clock period range")

    if timings["tRC"] < (
        timings["tRAS"] + timings["tRP"]
    ):

        warnings.append(
            "Review tRC versus tRAS + tRP"
        )

    # Manufacturer ID validation

    if result["bytes_used"] in (384, 512):

        for field in (
            "module_manufacturer",
            "dram_manufacturer"
        ):

            manufacturer = result[field]

            if not manufacturer["parity_valid"]:

                errors.append(
                    f"Manufacturer parity failed: {field}"
                )

            if not manufacturer["code_valid"]:

                errors.append(
                    f"Invalid manufacturer code: {field}"
                )

            if manufacturer["name"] == "Unknown Manufacturer":

                warnings.append(
                    f"Unknown manufacturer: {field}"
                )

        if result["manufacturing_year"] is None:

            errors.append(
                "Invalid manufacturing year BCD"
            )

        week = result["manufacturing_week"]

        if week is None or not 1 <= week <= 53:

            warnings.append(
                "Manufacturing week unavailable or invalid"
            )

        if not result["part_number"]:

            warnings.append(
                "Module part number is empty"
            )

    else:

        warnings.append(
            "Manufacturing section not declared as used"
        )

    # Q Technologies target validation

    for field, expected in TARGET_CONFIG.items():

        actual = result.get(field)

        if actual != expected:

            target_errors.append(
                f"{field}: expected {expected}, "
                f"received {actual}"
            )

    return {
        "status": (
            "PASS" if not errors else "FAIL"
        ),
        "target_status": (
            "PASS" if not target_errors else "FAIL"
        ),
        "errors": errors,
        "warnings": warnings,
        "target_errors": target_errors,
        "error_count": len(errors),
        "warning_count": len(warnings)
    }     
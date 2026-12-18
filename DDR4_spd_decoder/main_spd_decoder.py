"""Host-PC DDR4 SPD functional test and report generator.

Organization: Q Technologies R&D
Project: DDR4 16GB SO-DIMM SPD Decoder

Functions:
1. Verify 512-byte SPD binary
2. Compare original and readback SPD data
3. Verify CRC
4. Decode JEDEC SPD fields
5. Validate target configuration
6. Generate PASS / FAIL / INCOMPLETE
7. Generate TXT and CSV reports """

import argparse
import csv
import sys

from datetime import datetime, timezone
from pathlib import Path

from spd_decoder_constants import (
    SPD_SIZE,
    DDR4_TYPE,
    TARGET_CONFIG
)

from spd_decoder_decoder import decode_spd
from spd_decoder_validator import validate_spd
from spd_decoder_report import generate_report

PROJECT_DIR = Path(__file__).resolve().parent

def compare_spd(reference, readback):
    """Compare original and readback SPD images."""

    if not isinstance(reference, (bytes, bytearray)):
        raise TypeError(
            "Reference SPD must be bytes or bytearray"
        )

    if not isinstance(readback, (bytes, bytearray)):
        raise TypeError(
            "Readback SPD must be bytes or bytearray"
        )

    if len(reference) != SPD_SIZE:
        raise ValueError(
            f"Reference SPD must contain {SPD_SIZE} bytes"
        )

    if len(readback) != SPD_SIZE:
        raise ValueError(
            f"Readback SPD must contain {SPD_SIZE} bytes"
        )

    differences = []

    # Compare every byte from 0 to 511

    for offset in range(SPD_SIZE):

        expected = reference[offset]
        actual = readback[offset]

        if expected != actual:

            differences.append({

                "offset": offset,

                "expected": f"0x{expected:02X}",

                "actual": f"0x{actual:02X}"
            })

    mismatched_bytes = len(differences)

    matched_bytes = SPD_SIZE - mismatched_bytes

    return {

        "total_bytes": SPD_SIZE,

        "matched_bytes": matched_bytes,

        "mismatched_bytes": mismatched_bytes,

        "mismatch_offsets": [
            entry["offset"]
            for entry in differences
        ],

        "differences": differences, 

        "status": (
            "PASS"
            if mismatched_bytes == 0
            else "FAIL"
        )
    }

def main():

    parser = argparse.ArgumentParser(
        description=__doc__
    )

    # Input SPD binary

    parser.add_argument(
        "spd_file",
        type=Path,
        help="512-byte SPD input or EEPROM readback file"
    )

    # Reference SPD binary

    parser.add_argument(
        "--reference",
        type=Path,
        help="Original encoder SPD binary"
    )

    # Optional complete byte dump

    parser.add_argument(
        "--dump",
        action="store_true",
        help="Include all 512 bytes in TXT report"
    )

    # Output folder

    parser.add_argument(
        "--output-dir",
        type=Path,
        default=PROJECT_DIR / "output"
    )

    args = parser.parse_args()

    rows = []

    details = ""

    comparison_status = "NOT RUN"

    comparison_details = []

    stamp = datetime.now(
        timezone.utc
    ).isoformat(timespec="seconds")

    def record(name, expected, actual, status):

        rows.append({

            "test_id": f"SPD-{len(rows) + 1:02d}",

            "test_parameter": name,

            "expected": expected,

            "actual": actual,

            "status": status
        })

        print(
            f"{name:<32}: {status} "
            f"(actual: {actual})"
        )

    def check(name, expected, actual):

        record(
            name,
            expected,
            actual,

            "PASS"
            if actual == expected
            else "FAIL"
        )

    print("=" * 70)

    print("Q TECHNOLOGIES R&D")

    print("DDR4 SPD FUNCTIONAL TEST")

    print("=" * 70)

    print(f"Input SPD : {args.spd_file}")

    print(
        f"Reference : "
        f"{args.reference or 'Not supplied'}"
    )

    print(f"UTC       : {stamp}")

    print("=" * 70)

    try:

        spd = args.spd_file.read_bytes()

        print("\n[1] SPD INPUT VERIFICATION")

        print("-" * 70)

        check(
            "SPD Binary Size (bytes)",
            SPD_SIZE,
            len(spd)
        )

        if len(spd) != SPD_SIZE:

            raise ValueError(
                f"Expected {SPD_SIZE} bytes, "
                f"received {len(spd)} bytes"
            )

        print("\n[2] COMPARE 512 B")

        print("-" * 70)

        if args.reference is None:

            comparison_status = "NOT RUN"

            record(
                "Compare 512 B",
                "512 identical bytes",
                "No reference supplied",
                comparison_status
            )

        else:

            try:

                reference = args.reference.read_bytes()

                check(
                    "Reference Size (bytes)",
                    SPD_SIZE,
                    len(reference)
                )

                if len(reference) != SPD_SIZE:

                    raise ValueError(
                        f"Invalid reference size: "
                        f"{len(reference)} bytes"
                    )

                comparison = compare_spd(
                    reference,
                    spd
                )

                comparison_status = (
                    comparison["status"]
                )

                comparison_details = (
                    comparison["differences"]
                )

                check(
                    "Total Compared Bytes",
                    SPD_SIZE,
                    comparison["total_bytes"]
                )

                check(
                    "Matched Bytes",
                    SPD_SIZE,
                    comparison["matched_bytes"]
                )

                check(
                    "Mismatched Bytes",
                    0,
                    comparison["mismatched_bytes"]
                )

                record(
                    "Mismatch Offsets",

                    "None",

                    str(
                        comparison["mismatch_offsets"]
                    )
                    if comparison_details
                    else "None",

                    comparison_status
                )

                record(
                    "Compare 512 B",

                    f"{SPD_SIZE} identical bytes",

                    f"{comparison['matched_bytes']}"
                    f"/{SPD_SIZE} bytes matched",

                    comparison_status
                )

                # Display every mismatched byte

                for difference in comparison_details:

                    print(
                        f"Byte {difference['offset']}: "
                        f"Expected="
                        f"{difference['expected']}, "
                        f"Actual="
                        f"{difference['actual']}"
                    )

            except (OSError, ValueError, TypeError) as exc:

                comparison_status = "FAIL"

                record(
                    "Compare 512 B",
                    "Valid reference SPD",
                    str(exc),
                    comparison_status
                )

        print("\n[3] DDR4 MEMORY TYPE")

        print("-" * 70)

        check(
            "DDR4 Memory Type",
            f"0x{DDR4_TYPE:02X}",
            f"0x{spd[2]:02X}"
        )

        if spd[2] != DDR4_TYPE:

            raise ValueError(
                "Input is not DDR4 SPD"
            )

        print("\n[4] DECODE SPD")

        print("-" * 70)

        result = decode_spd(spd)

        record(
            "SPD Decoding",
            "Decoded dictionary",
            "Completed",
            "PASS"
        )

        byte_records = result.get(
            "byte_dump", []
        )

        check(
            "Decoded Byte Records",
            SPD_SIZE,
            len(byte_records)
        )

        # Verify exact address coverage

        actual_offsets = [
            entry["offset"]
            for entry in byte_records
        ]

        record(
            "Byte 0-511 Coverage",

            "All 512 consecutive offsets",

            "Complete"
            if actual_offsets == list(range(SPD_SIZE))
            else "Incomplete",

            "PASS"
            if actual_offsets == list(range(SPD_SIZE))
            else "FAIL"
        )

        print("\n[5] CRC CHECK")

        print("-" * 70)

        for key, label in (

            (
                "base_crc",
                "Base CRC Verification"
            ),

            (
                "module_crc",
                "Module CRC Verification"
            )
        ):

            if (
                key == "module_crc"
                and result["bytes_used"] == 128
            ):

                record(
                    label,
                    "Applicable CRC",
                    "Module section not declared",
                    "NOT APPLICABLE"
                )

                continue

            crc = result[key]

            record(
                label,

                f"0x{crc['stored']:04X}",

                f"0x{crc['calculated']:04X}",

                "PASS"
                if crc["valid"]
                else "FAIL"
            )

        print("\n[6] DDR4 TARGET CONFIGURATION")

        print("-" * 70)

        for field, expected in TARGET_CONFIG.items():

            check(
                field,
                expected,
                result.get(field)
            )

        print("\n[7] SPD VALIDATION")

        print("-" * 70)

        validation = validate_spd(result)

        check(
            "SPD Validation",
            "PASS",
            validation["status"]
        )

        check(
            "Target Validation",
            "PASS",
            validation["target_status"]
        )

        print(
            f"Total Errors   : "
            f"{validation['error_count']}"
        )

        print(
            f"Total Warnings : "
            f"{validation['warning_count']}"
        )

        for key, label in (

            ("errors", "ERROR"),

            ("warnings", "WARNING"),

            ("target_errors", "TARGET MISMATCH")
        ):

            for message in validation[key]:

                print(
                    f"[{label}] {message}"
                )

        details = generate_report(
            result,
            validation,
            include_dump=args.dump
        )

    except (
        OSError,
        ValueError,
        TypeError,
        KeyError,
        RuntimeError
    ) as exc:

        record(
            "SPD Processing",
            "Successful processing",
            str(exc),
            "FAIL"
        )

        details = (
            f"SPD processing stopped: {exc}"
        )

    if any(
        row["status"] == "FAIL"
        for row in rows
    ):

        status = "FAIL"

    elif comparison_status != "PASS":

        status = "INCOMPLETE"

    elif any(
        row["status"] == "NOT RUN"
        for row in rows
    ):

        status = "INCOMPLETE"

    else:

        status = "PASS"

    rows.append({

        "test_id": "OVERALL",

        "test_parameter": "SPD functional result",

        "expected": "PASS",

        "actual": status,

        "status": status
    })

    try:

        args.output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        txt_path = (
            args.output_dir / "spd_report.txt"
        )

        csv_path = (
            args.output_dir / "spd_test_log.csv"
        )

        comparison_path = (
            args.output_dir
            / "spd_comparison_details.csv"
        )

        summary = "\n".join(

            f"{row['test_parameter']}: "
            f"{row['status']} | "
            f"expected={row['expected']} | "
            f"actual={row['actual']}"

            for row in rows
        )

        mismatch_summary = "\n".join(

            f"Byte {entry['offset']}: "
            f"Expected={entry['expected']}, "
            f"Actual={entry['actual']}"

            for entry in comparison_details
        )

        if not mismatch_summary:

            mismatch_summary = (
                "No mismatches"
                if comparison_status == "PASS"
                else "No valid comparison details"
            )

        txt_path.write_text(

            f"UTC: {stamp}\n"

            f"Input: {args.spd_file}\n"

            f"Reference: {args.reference}\n\n"

            f"{details}\n\n"

            f"FUNCTIONAL SUMMARY\n"

            f"{summary}\n\n"

            f"512-BYTE COMPARISON DETAILS\n"

            f"{mismatch_summary}\n\n"

            f"OVERALL RESULT: {status}\n",

            encoding="utf-8"
        )

        with csv_path.open(

            "w",

            newline="",

            encoding="utf-8"

        ) as handle:

            fields = [

                "timestamp_utc",

                "input_file",

                "reference_file",

                "test_id",

                "test_parameter",

                "expected",

                "actual",

                "status"
            ]

            writer = csv.DictWriter(
                handle,
                fieldnames=fields
            )

            writer.writeheader()

            for row in rows:

                writer.writerow({

                    "timestamp_utc": stamp,

                    "input_file": str(
                        args.spd_file
                    ),

                    "reference_file": str(
                        args.reference or ""
                    ),

                    **row
                })

        with comparison_path.open(

            "w",

            newline="",

            encoding="utf-8"

        ) as handle:

            writer = csv.DictWriter(

                handle,

                fieldnames=[
                    "offset",
                    "expected",
                    "actual"
                ]
            )

            writer.writeheader() 

            writer.writerows(
                comparison_details
            )

        print("\n[8] CSV LOG FILE") 

        print("-" * 70)

        print(f"TXT Report     : {txt_path}")

        print(f"CSV Log        : {csv_path}")

        print(f"Comparison CSV : {comparison_path}")

        print("Report Generation: PASS")

    except OSError as exc:

        print(

            f"Report saving: FAIL ({exc})",

            file=sys.stderr
        )

        print("OVERALL RESULT: FAIL")

        return 1

    print("\n" + "=" * 70)

    print("FINAL FUNCTIONAL TEST SUMMARY")

    print("=" * 70)

    print(
        f"Compare 512 B   : {comparison_status}"
    )

    print(
        f"Overall Result  : {status}"
    )

    if status == "INCOMPLETE":

        print(
            "Required comparison or test "
            "has not been completed."
        )

    print("=" * 70)

    # Exit codes: # 0 = PASS
    # 1 = FAIL # 2 = INCOMPLETE 

    return {

        "PASS": 0,

        "FAIL": 1,

        "INCOMPLETE": 2

    }[status]

if __name__ == "__main__":

    sys.exit(main())  
 
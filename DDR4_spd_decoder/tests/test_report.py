"""Unit tests for DDR4 SPD report generation.""" 

import unittest

from spd_decoder_report import generate_report


def valid_report_result():
    """Create sample decoded DDR4 16GB SPD data."""

    return {
        # General information
        "spd_revision": "1.1",
        "bytes_used": 384,
        "bytes_total": 512,
        "memory_type": "DDR4",
        "module_type": "SO-DIMM",
        "density_mbit": 16384,
        "device_width": 8,
        "ranks": 1,
        "organization": "1Rx8",
        "bus_width": 64,
        "bus_extension": 0,
        "devices_per_rank": 8,
        "capacity_mib": 16384,
        "capacity_gib": 16,
        "ecc": False,
        "package_type": "Monolithic",
        "row_address_bits": 17,
        "column_address_bits": 10,
        "bank_address_bits": 2,
        "bank_group_bits": 2,
        "thermal_sensor": False,
        "mtb_ps": 125,
        "ftb_ps": 1,
        "speed_mts": 3200,

        # Timing information
        "cas_latencies": [20, 22, 24],

        "timings_ps": {
            "tCKAVGmin": 625,
            "tCKAVGmax": 1600,
            "tAA": 13750,
            "tRCD": 13750,
            "tRP": 13750,
            "tRAS": 32000,
            "tRC": 45750,
            "tRFC1": 550000,
            "tRFC2": 350000,
            "tRFC4": 260000,
            "tFAW": 21000,
            "tWR": 15000,
            "tWTR_S": 2500,
            "tWTR_L": 7500
        },

        # Manufacturer information
        "module_manufacturer": {
            "name": "Q Technologies",
            "raw_id": "TEST-ID",
            "parity_valid": True
        },

        "dram_manufacturer": {
            "name": "Micron Technology",
            "raw_id": "80 2C",
            "parity_valid": True
        },

        "part_number": "QTECH-DDR4-16GB",
        "serial_number": "00000001",
        "manufacturing_year": 2026,
        "manufacturing_week": 50,
        "manufacturing_location": 1,
        "module_revision": 1,
        "dram_stepping": 1,

        # CRC information
        "base_crc": {
            "stored": 0x1234,
            "calculated": 0x1234,
            "valid": True
        },

        "module_crc": {
            "stored": 0x5678,
            "calculated": 0x5678,
            "valid": True
        },

        # Synthetic 512-byte inspection data
        "byte_dump": [
            {
                "offset": offset,
                "hex": f"{offset % 256:02X}",
                "binary": f"{offset % 256:08b}",
                "decimal": offset % 256
            }
            for offset in range(512)
        ]
    }


def valid_validation_result():
    """Create successful validation results."""

    return {
        "status": "PASS",
        "target_status": "PASS",
        "errors": [],
        "warnings": [],
        "target_errors": [],
        "error_count": 0,
        "warning_count": 0
    }


class TestSPDReport(unittest.TestCase):
    """Verify DDR4 SPD report generation."""

    def setUp(self):
        """Prepare fresh test data before each test."""

        self.result = valid_report_result()
        self.validation = valid_validation_result()

    # -------------------------------------------------
    # 1. Basic report verification
    # -------------------------------------------------

    def test_report_returns_string(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIsInstance(report, str)
        self.assertTrue(report)

    def test_company_name(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "Q TECHNOLOGIES R&D",
            report
        )

    def test_report_title(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "DDR4 SPD DECODER REPORT",
            report
        )

    def test_confidential_header(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "CONFIDENTIAL - INTERNAL USE ONLY",
            report
        ) 

    def test_general_information(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "GENERAL INFORMATION",
            report
        )

    def test_spd_total_bytes(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            f"{'SPD Total Bytes':<24}: 512",
            report
        )

    def test_memory_type(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            f"{'Memory Type':<24}: DDR4",
            report
        )

    def test_module_type(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            f"{'Module Type':<24}: SO-DIMM",
            report
        )

    def test_module_capacity(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            f"{'Capacity GiB':<24}: 16",
            report
        )

    def test_module_speed(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            f"{'Speed MT/s':<24}: 3200",
            report
        )

    def test_module_organization(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            f"{'Organization':<24}: 1Rx8",
            report
        )

    def test_device_width(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            f"{'Device Width':<24}: 8",
            report
        )

    def test_primary_bus_width(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            f"{'Primary Bus Width':<24}: 64",
            report
        )

    def test_non_ecc(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            f"{'ECC':<24}: False",
            report
        )

    # -------------------------------------------------
    # 3. Timing information verification
    # -------------------------------------------------

    def test_timing_section(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "TIMING INFORMATION",
            report
        )

    def test_cas_latencies(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "CAS Latencies: [20, 22, 24]",
            report
        )

    def test_timing_values(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            f"{'tCKAVGmin':<18}: "
            f"{625:>8} ps (0.625 ns)",
            report
        )

    def test_ps_to_ns_conversion(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            f"{'tAA':<18}: "
            f"{13750:>8} ps (13.750 ns)",
            report
        )

    def test_manufacturing_section(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "MANUFACTURING INFORMATION",
            report
        )

    def test_module_manufacturer(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "module_manufacturer: Q Technologies",
            report
        )

    def test_dram_manufacturer(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "dram_manufacturer: Micron Technology",
            report
        )

    def test_manufacturer_parity_pass(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertEqual(
            report.count("Parity: PASS"),
            2
        )

    def test_manufacturer_parity_fail(self):

        self.result[
            "dram_manufacturer"
        ]["parity_valid"] = False

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "Parity: FAIL",
            report
        )

    def test_part_number(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "Part Number: QTECH-DDR4-16GB",
            report
        )

    def test_serial_number(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "Serial Number: 00000001",
            report
        )

    def test_manufacturing_date(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "Manufacturing Year: 2026",
            report
        )

        self.assertIn(
            "Manufacturing Week: 50",
            report
        )

    def test_manufacturing_unavailable(self):

        self.result["bytes_used"] = 256

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "Manufacturing information unavailable",
            report
        )

        self.assertNotIn(
            "Part Number:",
            report
        )

    def test_crc_section(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "CRC VERIFICATION",
            report
        )

    def test_base_crc_values(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "BASE_CRC",
            report
        )

        self.assertIn(
            "Stored CRC: 0x1234",
            report
        )

        self.assertIn(
            "Calculated CRC: 0x1234",
            report
        )

    def test_module_crc_values(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "MODULE_CRC",
            report
        )

        self.assertIn(
            "Stored CRC: 0x5678",
            report
        )

        self.assertIn(
            "Calculated CRC: 0x5678",
            report
        )

    def test_crc_pass(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertEqual(
            report.count("CRC Status: PASS"),
            2
        )

    def test_base_crc_fail(self):

        self.result["base_crc"]["calculated"] = 0x9999
        self.result["base_crc"]["valid"] = False

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "CRC Status: FAIL",
            report
        )

        self.assertIn(
            "Calculated CRC: 0x9999",
            report
        )

    def test_module_crc_fail(self):

        self.result["module_crc"]["calculated"] = 0xAAAA
        self.result["module_crc"]["valid"] = False

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "CRC Status: FAIL",
            report
        )

        self.assertIn(
            "Calculated CRC: 0xAAAA",
            report
        )

    def test_module_crc_not_applicable(self):

        self.result["bytes_used"] = 128

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "Module CRC: NOT APPLICABLE",
            report
        )

        self.assertNotIn(
            "Stored CRC: 0x5678",
            report
        )

    def test_validation_section(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "VALIDATION REPORT",
            report
        )

    def test_spd_status_pass(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "SPD Status: PASS",
            report
        )

    def test_spd_status_fail(self):

        self.validation["status"] = "FAIL"

        self.validation["errors"] = [
            "Base CRC verification failed"
        ]

        self.validation["error_count"] = 1

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "SPD Status: FAIL",
            report
        )

    def test_target_status_pass(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "Target Status: PASS",
            report
        )

    def test_target_status_fail(self):

        self.validation["target_status"] = "FAIL"

        self.validation["target_errors"] = [
            "speed_mts: expected 3200, received 2666"
        ]

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "Target Status: FAIL",
            report
        )

    def test_error_message(self):

        self.validation["status"] = "FAIL"

        self.validation["errors"] = [
            "Base CRC verification failed"
        ]

        self.validation["error_count"] = 1

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "[ERROR] Base CRC verification failed",
            report
        )

    def test_warning_message(self):

        self.validation["warnings"] = [
            "Module part number is empty"
        ]

        self.validation["warning_count"] = 1

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "[WARNING] Module part number is empty",
            report
        )

    def test_target_mismatch_message(self):

        self.validation["target_status"] = "FAIL"

        self.validation["target_errors"] = [
            "capacity_gib: expected 16, received 32"
        ]

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "[TARGET MISMATCH] "
            "capacity_gib: expected 16, received 32",
            report
        )

    def test_error_count(self):

        self.validation["status"] = "FAIL"

        self.validation["errors"] = [
            "Error one",
            "Error two"
        ]

        self.validation["error_count"] = 2

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "Total Errors: 2",
            report
        )

    def test_warning_count(self):

        self.validation["warnings"] = [
            "Warning one",
            "Warning two"
        ]

        self.validation["warning_count"] = 2

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertIn(
            "Total Warnings: 2",
            report
        )

    def test_byte_dump_disabled(self):

        report = generate_report(
            self.result,
            self.validation,
            include_dump=False
        )

        self.assertNotIn(
            "512-BYTE SPD INSPECTION",
            report
        )

    def test_byte_dump_enabled(self):

        report = generate_report(
            self.result,
            self.validation,
            include_dump=True
        )

        self.assertIn(
            "512-BYTE SPD INSPECTION",
            report
        )

    def test_byte_dump_header(self):

        report = generate_report(
            self.result,
            self.validation,
            include_dump=True
        )

        self.assertIn(
            "OFFSET  HEX    BINARY    DECIMAL",
            report
        )

    def test_byte_dump_first_byte(self):

        report = generate_report(
            self.result,
            self.validation,
            include_dump=True
        )

        self.assertIn(
            "000     00   00000000    0",
            report
        )

    def test_byte_dump_last_byte(self):

        report = generate_report(
            self.result,
            self.validation,
            include_dump=True
        )

        self.assertIn(
            "511     FF   11111111  255",
            report
        )

    def test_complete_512_byte_dump(self):

        report = generate_report(
            self.result,
            self.validation,
            include_dump=True
        )

        dump_section = report.split(
            "OFFSET  HEX    BINARY    DECIMAL\n",
            1
        )[1]

        rows = [
            line
            for line in dump_section.splitlines()
            if line.strip()
            and line[0].isdigit()
        ]

        self.assertEqual(len(rows), 512)

        for offset, row in enumerate(rows):

            self.assertEqual(
                int(row.split()[0]),
                offset
            )

    def test_report_footer(self):

        report = generate_report(
            self.result,
            self.validation
        )

        self.assertTrue(
            report.endswith("=" * 65)
        )

if __name__ == "__main__":
    unittest.main(verbosity=2) 

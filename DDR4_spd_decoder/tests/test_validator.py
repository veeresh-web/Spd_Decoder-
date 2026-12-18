"""Unit tests for DDR4 SPD validation."""

import unittest

from spd_decoder_validator import validate_spd


def valid_spd_result():
    """Create a valid DDR4 16GB SPD test fixture."""

    return {
        # SPD size and revision
        "byte_0": 0x23,
        "bytes_total": 512,
        "bytes_used": 384,
        "major_revision": 1,
        "minor_revision": 1,

        # Module configuration
        "module_type": "SO-DIMM",
        "hybrid_module": False,
        "monolithic": True,
        "voltage_1v2_operable": True,

        # DRAM organization
        "density_mbit": 16384,
        "device_width": 8,
        "ranks": 1,
        "bus_width": 64,
        "bus_extension": 0,
        "capacity_gib": 16,

        # DRAM geometry
        "bank_address_bits": 2,
        "bank_group_bits": 2,
        "row_address_bits": 17,
        "column_address_bits": 10,

        # CRC information
        "base_crc": {
            "valid": True
        },

        "module_crc": {
            "valid": True
        },

        # Speed and timing
        "timebase_valid": True,
        "speed_mts": 3200,
        "cas_latencies": [20, 22, 24],
        "cas_reserved_bit": False,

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
            "tRRD_S": 2500,
            "tRRD_L": 4900,
            "tCCD_L": 5000,
            "tWR": 15000,
            "tWTR_S": 2500,
            "tWTR_L": 7500
        },

        # Manufacturer information
        "module_manufacturer": {
            "name": "Test Module Manufacturer",
            "parity_valid": True,
            "code_valid": True
        },

        "dram_manufacturer": {
            "name": "Micron Technology",
            "parity_valid": True,
            "code_valid": True
        },

        "manufacturing_year": 2026,
        "manufacturing_week": 50,
        "part_number": "QTECH-DDR4-16GB"
    }


class TestSPDValidator(unittest.TestCase):
    """Verify DDR4 SPD validator functionality."""

    def setUp(self):
        """Create fresh test data before every test."""
        self.result = valid_spd_result()

    # -------------------------------------------------
    # 1. Valid SPD configuration
    # -------------------------------------------------

    def test_valid_spd(self):

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "PASS")
        self.assertEqual(output["target_status"], "PASS")
        self.assertEqual(output["error_count"], 0)
        self.assertEqual(output["warning_count"], 0)
        self.assertEqual(output["errors"], [])
        self.assertEqual(output["target_errors"], [])

    # -------------------------------------------------
    # 2. SPD size validation
    # -------------------------------------------------

    def test_invalid_spd_size(self):

        self.result["bytes_total"] = 256

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid SPD total size",
            output["errors"]
        )

    def test_invalid_bytes_used(self):

        self.result["bytes_used"] = 100

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid SPD bytes-used code",
            output["errors"]
        )

    def test_reserved_byte_zero(self):

        self.result["byte_0"] = 0xA3

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Reserved Byte 0 bit is set",
            output["errors"]
        )

    # -------------------------------------------------
    # 3. SPD revision and module type
    # -------------------------------------------------

    def test_invalid_spd_revision(self):

        self.result["major_revision"] = 2

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Unsupported SPD revision",
            output["errors"]
        )

    def test_invalid_module_type(self):

        self.result["module_type"] = "Unknown"

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid module type",
            output["errors"]
        )

    # -------------------------------------------------
    # 4. DRAM organization
    # -------------------------------------------------

    def test_invalid_density(self):

        self.result["density_mbit"] = None

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid SPD field: density_mbit",
            output["errors"]
        )

    def test_invalid_device_width(self):

        self.result["device_width"] = None

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid SPD field: device_width",
            output["errors"]
        )

    def test_invalid_bus_width(self):

        self.result["bus_width"] = None

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid SPD field: bus_width",
            output["errors"]
        )

    def test_invalid_capacity(self):

        self.result["capacity_gib"] = None

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid or unsupported module capacity",
            output["errors"]
        )

    def test_invalid_geometry(self):

        self.result["row_address_bits"] = 16

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "DRAM density and geometry mismatch",
            output["errors"]
        )

    def test_hybrid_module(self):

        self.result["hybrid_module"] = True

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Hybrid module decoding not supported",
            output["errors"]
        )

    def test_invalid_voltage(self):

        self.result["voltage_1v2_operable"] = False

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "DDR4 1.2V operability not declared",
            output["errors"]
        )

    # -------------------------------------------------
    # 5. CRC validation
    # -------------------------------------------------

    def test_base_crc_failure(self):

        self.result["base_crc"]["valid"] = False

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Base CRC verification failed",
            output["errors"]
        )

    def test_module_crc_failure(self):

        self.result["module_crc"]["valid"] = False

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Module CRC verification failed",
            output["errors"]
        )

    def test_both_crc_failure(self):

        self.result["base_crc"]["valid"] = False
        self.result["module_crc"]["valid"] = False

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")
        self.assertEqual(output["error_count"], 2)

    # -------------------------------------------------
    # 6. Timing validation
    # -------------------------------------------------

    def test_invalid_timebase(self):

        self.result["timebase_valid"] = False

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid DDR4 timebase",
            output["errors"]
        )

    def test_invalid_memory_speed(self):

        self.result["speed_mts"] = None

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid memory speed",
            output["errors"]
        )

    def test_empty_cas_latencies(self):

        self.result["cas_latencies"] = []

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "CAS latency bitmap is empty",
            output["errors"]
        )

    def test_reserved_cas_bit(self):

        self.result["cas_reserved_bit"] = True

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Reserved CAS bit is set",
            output["errors"]
        )

    def test_invalid_required_timing(self):

        self.result["timings_ps"]["tAA"] = 0

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid timing: tAA",
            output["errors"]
        )

    def test_optional_timing_warning(self):

        self.result["timings_ps"]["tWR"] = 0

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "PASS")

        self.assertIn(
            "Timing not declared: tWR",
            output["warnings"]
        )

    def test_invalid_clock_period(self):

        self.result["timings_ps"]["tCKAVGmax"] = 500

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid clock period range",
            output["errors"]
        )

    def test_trc_warning(self):

        self.result["timings_ps"]["tRC"] = 40000

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "PASS")

        self.assertIn(
            "Review tRC versus tRAS + tRP",
            output["warnings"]
        )

    # -------------------------------------------------
    # 7. Manufacturer validation
    # -------------------------------------------------

    def test_manufacturer_parity_failure(self):

        self.result[
            "dram_manufacturer"
        ]["parity_valid"] = False

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Manufacturer parity failed: dram_manufacturer",
            output["errors"]
        )

    def test_invalid_manufacturer_code(self):

        self.result[
            "module_manufacturer"
        ]["code_valid"] = False

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid manufacturer code: module_manufacturer",
            output["errors"]
        )

    def test_unknown_manufacturer(self):

        self.result[
            "module_manufacturer"
        ]["name"] = "Unknown Manufacturer"

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "PASS")

        self.assertIn(
            "Unknown manufacturer: module_manufacturer",
            output["warnings"]
        )

    def test_invalid_manufacturing_year(self):

        self.result["manufacturing_year"] = None

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "FAIL")

        self.assertIn(
            "Invalid manufacturing year BCD",
            output["errors"]
        )

    def test_invalid_manufacturing_week(self):

        self.result["manufacturing_week"] = 54

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "PASS")

        self.assertIn(
            "Manufacturing week unavailable or invalid",
            output["warnings"]
        )

    def test_empty_part_number(self):

        self.result["part_number"] = ""

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "PASS")

        self.assertIn(
            "Module part number is empty",
            output["warnings"]
        )

    def test_manufacturing_section_not_used(self):

        self.result["bytes_used"] = 256
        self.result["byte_0"] = 0x22

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "PASS")

        self.assertIn(
            "Manufacturing section not declared as used",
            output["warnings"]
        )

    # -------------------------------------------------
    # 8. Q Technologies target configuration
    # -------------------------------------------------

    def test_target_capacity_mismatch(self):

        self.result["capacity_gib"] = 32

        output = validate_spd(self.result)

        self.assertEqual(output["target_status"], "FAIL")

        self.assertIn(
            "capacity_gib: expected 16, received 32",
            output["target_errors"]
        )

    def test_target_speed_mismatch(self):

        self.result["speed_mts"] = 2666

        output = validate_spd(self.result)

        self.assertEqual(output["target_status"], "FAIL")

        self.assertIn(
            "speed_mts: expected 3200, received 2666",
            output["target_errors"]
        )

    def test_target_rank_mismatch(self):

        self.result["ranks"] = 2

        output = validate_spd(self.result)

        self.assertEqual(output["target_status"], "FAIL")

        self.assertIn(
            "ranks: expected 1, received 2",
            output["target_errors"]
        )

    def test_target_ecc_mismatch(self):

        self.result["bus_extension"] = 8

        output = validate_spd(self.result)

        self.assertEqual(output["target_status"], "FAIL")

        self.assertIn(
            "bus_extension: expected 0, received 8",
            output["target_errors"]
        )

    def test_target_module_type_mismatch(self):

        self.result["module_type"] = "UDIMM"

        output = validate_spd(self.result)

        self.assertEqual(output["target_status"], "FAIL")

        self.assertIn(
            "module_type: expected SO-DIMM, received UDIMM",
            output["target_errors"]
        )

    # -------------------------------------------------
    # 9. Final validation output
    # -------------------------------------------------

    def test_output_structure(self):

        output = validate_spd(self.result)

        expected_keys = {
            "status",
            "target_status",
            "errors",
            "warnings",
            "target_errors",
            "error_count",
            "warning_count"
        }

        self.assertEqual(
            set(output.keys()),
            expected_keys
        )

    def test_error_count(self):

        self.result["base_crc"]["valid"] = False
        self.result["voltage_1v2_operable"] = False

        output = validate_spd(self.result)

        self.assertEqual(output["error_count"], 2)

        self.assertEqual(
            output["error_count"],
            len(output["errors"])
        )

    def test_warning_count(self):

        self.result["part_number"] = ""
        self.result["manufacturing_week"] = 54

        output = validate_spd(self.result)

        self.assertEqual(output["warning_count"], 2)

        self.assertEqual(
            output["warning_count"],
            len(output["warnings"])
        )

    def test_general_pass_target_fail(self):

        self.result["speed_mts"] = 2666

        output = validate_spd(self.result)

        self.assertEqual(output["status"], "PASS")

        self.assertEqual(output["target_status"], "FAIL")

if __name__ == "__main__":
    unittest.main(verbosity=2)    

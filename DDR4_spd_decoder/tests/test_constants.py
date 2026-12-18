"""Unit tests for DDR4 SPD constants."""

import unittest 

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
    MODULE_CRC_OFFSET,
    MANUFACTURERS,
    TARGET_CONFIG,
)


class TestSPDConstants(unittest.TestCase):
    """Test JEDEC DDR4 SPD constants."""

    def test_spd_size(self):
        """SPD EEPROM must contain 512 bytes."""
        self.assertEqual(SPD_SIZE, 512)

    def test_ddr4_type(self):
        """DDR4 memory type must be 0x0C."""
        self.assertEqual(DDR4_TYPE, 0x0C)

    def test_medium_timebase(self):
        """DDR4 MTB must be 125 ps."""
        self.assertEqual(MTB_PS, 125)

    def test_fine_timebase(self):
        """DDR4 FTB must be 1 ps."""
        self.assertEqual(FTB_PS, 1)

    def test_bytes_used(self):
        self.assertEqual(BYTES_USED[1], 128)
        self.assertEqual(BYTES_USED[2], 256)
        self.assertEqual(BYTES_USED[3], 384)
        self.assertEqual(BYTES_USED[4], 512)

    def test_bytes_total(self):
        self.assertEqual(BYTES_TOTAL[1], 256)
        self.assertEqual(BYTES_TOTAL[2], 512)

    def test_module_type(self):
        """Byte 3 value 0x03 represents SO-DIMM."""
        self.assertEqual(MODULE_TYPES[0x03], "SO-DIMM")

    def test_dram_density(self):
        """Density code 6 represents 16384 Mibit."""
        self.assertEqual(DRAM_DENSITY[6], 16384)

    def test_bank_address(self):
        self.assertEqual(BANK_ADDRESS[0], 2)
        self.assertEqual(BANK_ADDRESS[1], 3)

    def test_bank_group(self):
        self.assertEqual(BANK_GROUP[0], 0)
        self.assertEqual(BANK_GROUP[1], 1)
        self.assertEqual(BANK_GROUP[2], 2)

    def test_row_address(self):
        self.assertEqual(ROW_ADDRESS[0], 12)
        self.assertEqual(ROW_ADDRESS[5], 17)
        self.assertEqual(ROW_ADDRESS[6], 18)

    def test_column_address(self):
        self.assertEqual(COLUMN_ADDRESS[0], 9)
        self.assertEqual(COLUMN_ADDRESS[1], 10)
        self.assertEqual(COLUMN_ADDRESS[2], 11)
        self.assertEqual(COLUMN_ADDRESS[3], 12)

    def test_device_width(self):
        self.assertEqual(DEVICE_WIDTH[0], 4)
        self.assertEqual(DEVICE_WIDTH[1], 8)
        self.assertEqual(DEVICE_WIDTH[2], 16)
        self.assertEqual(DEVICE_WIDTH[3], 32)

    def test_bus_width(self):
        self.assertEqual(BUS_WIDTH[0], 8)
        self.assertEqual(BUS_WIDTH[1], 16)
        self.assertEqual(BUS_WIDTH[2], 32)
        self.assertEqual(BUS_WIDTH[3], 64)

    def test_bus_extension(self):
        self.assertEqual(BUS_EXTENSION[0], 0)
        self.assertEqual(BUS_EXTENSION[1], 8)

    def test_base_crc_locations(self):
        """Base configuration CRC covers bytes 0-125."""
        self.assertEqual(BASE_CRC_START, 0)
        self.assertEqual(BASE_CRC_END, 126)
        self.assertEqual(BASE_CRC_OFFSET, 126)

    def test_module_crc_locations(self):
        """Module-specific CRC covers bytes 128-253."""
        self.assertEqual(MODULE_CRC_START, 128)
        self.assertEqual(MODULE_CRC_END, 254)
        self.assertEqual(MODULE_CRC_OFFSET, 254)

    def test_micron_manufacturer(self):
        self.assertEqual(
            MANUFACTURERS[(0, 0x2C)],
            "Micron Technology",
        )

    def test_samsung_manufacturer(self):
        self.assertEqual(
            MANUFACTURERS[(0, 0x4E)],
            "Samsung",
        )

    def test_sk_hynix_manufacturer(self):
        self.assertEqual(
            MANUFACTURERS[(0, 0x2D)],
            "SK hynix",
        )

    def test_target_module_type(self):
        self.assertEqual(
            TARGET_CONFIG["module_type"],
            "SO-DIMM",
        )

    def test_target_density(self):
        self.assertEqual(
            TARGET_CONFIG["density_mbit"],
            16384,
        )

    def test_target_device_width(self):
        self.assertEqual(
            TARGET_CONFIG["device_width"],
            8,
        )

    def test_target_rank_count(self):
        self.assertEqual(
            TARGET_CONFIG["ranks"],
            1,
        )

    def test_target_bus_width(self):
        self.assertEqual(
            TARGET_CONFIG["bus_width"],
            64,
        )

    def test_target_bus_extension(self):
        self.assertEqual(
            TARGET_CONFIG["bus_extension"],
            0,
        )

    def test_target_capacity(self):
        self.assertEqual(
            TARGET_CONFIG["capacity_gib"],
            16,
        )

    def test_target_speed(self):
        self.assertEqual(
            TARGET_CONFIG["speed_mts"],
            3200,
        )

    def test_complete_target_configuration(self):
        """Verify complete Q Technologies target configuration."""

        expected = {
            "module_type": "SO-DIMM",
            "density_mbit": 16384,
            "device_width": 8,
            "ranks": 1,
            "bus_width": 64,
            "bus_extension": 0,
            "capacity_gib": 16,
            "speed_mts": 3200,
        }

        self.assertEqual(TARGET_CONFIG, expected)


if __name__ == "__main__":
    unittest.main(verbosity=2)   
"""Unit tests for the DDR4 SPD decoder."""

import unittest
from binascii import crc_hqx

from spd_decoder_decoder import (
    decode_spd,
    signed_byte,
    decode_bcd
)

def create_sample_spd():
    """Synthetic decoder fixture, not for EEPROM programming."""

    spd = bytearray(512)

    # General SPD information
    spd[0:7] = bytes([
        0x23, 0x11, 0x0C, 0x03,
        0x86, 0x29, 0x00
    ])

    # Voltage, rank and bus width
    spd[11:14] = bytes([3, 1, 3])

    # Memory speed and timings
    spd[18] = 5
    spd[19] = 13
    spd[124] = 0xE7

    # CAS latency bitmap
    spd[20:24] = sum(
        1 << (cl - 7)
        for cl in (20, 22, 24)
    ).to_bytes(4, "little")

    spd[24:27] = bytes([110, 110, 110])

    spd[27:30] = bytes([0x11, 0, 0x6E])

    # Refresh timing
    for offset, value in (
        (30, 4400),
        (32, 2800),
        (34, 2080)
    ):
        spd[offset:offset + 2] = (
            value.to_bytes(2, "little")
        )

    spd[37:46] = bytes([
        168, 20, 40, 40,
        0, 120, 0, 20, 60
    ])

    # Manufacturer and date
    spd[320:325] = bytes([
        0x80, 0x2C, 1, 0x26, 0x50
    ])

    # Serial number
    spd[325:329] = bytes.fromhex(
        "00000001"
    )

    # Part number
    spd[329:349] = (
        b"SYNTHETIC-TEST-ONLY".ljust(20, b" ")
    )

    # DRAM manufacturer
    spd[350:352] = bytes([0x80, 0x2C])

    # Independent CRC generation
    for start, end in (
        (0, 126),
        (128, 254)
    ):

        crc = crc_hqx(spd[start:end], 0)

        spd[end:end + 2] = crc.to_bytes(
            2, "little"
        )

    return bytes(spd)

class TestSPDDecoder(unittest.TestCase):

    def setUp(self):

        self.spd = create_sample_spd()

        self.result = decode_spd(self.spd)

    # 01. SPD size
    def test_spd_size(self):

        self.assertEqual(len(self.spd), 512)

        self.assertEqual(
            len(self.result["byte_dump"]), 512
        )

    # 02. General information
    def test_general_information(self):

        expected = {
            "bytes_used": 384,
            "bytes_total": 512,
            "spd_revision": "1.1",
            "memory_type": "DDR4 SDRAM",
            "module_type": "SO-DIMM"
        }

        for key, value in expected.items():

            with self.subTest(field=key):

                self.assertEqual(
                    self.result[key], value
                )

    # 03. DRAM geometry
    def test_geometry(self):

        expected = {
            "density_mbit": 16384,
            "row_address_bits": 17,
            "column_address_bits": 10,
            "bank_address_bits": 2,
            "bank_group_bits": 2
        }

        for key, value in expected.items():

            with self.subTest(field=key):

                self.assertEqual(
                    self.result[key], value
                )

    # 04. Module organization
    def test_organization(self):

        expected = {
            "device_width": 8,
            "ranks": 1,
            "bus_width": 64,
            "bus_extension": 0,
            "organization": "1Rx8",
            "ecc": "Non-ECC",
            "devices_per_rank": 8
        }

        for key, value in expected.items():

            with self.subTest(field=key):

                self.assertEqual(
                    self.result[key], value
                )

    # 05. Capacity
    def test_capacity(self):

        self.assertEqual(
            self.result["capacity_gib"], 16
        )

        self.assertEqual(
            self.result["capacity_mib"], 16384
        )

    # 06. Dual rank capacity
    def test_dual_rank_capacity(self):

        spd = bytearray(self.spd)

        spd[12] = 0x09

        result = decode_spd(spd)

        self.assertEqual(
            result["capacity_gib"], 32
        )

    # 07. Memory speed
    def test_memory_speed(self):

        self.assertEqual(
            self.result["speed_mts"], 3200
        )

    # 08. Timing parameters
    def test_timings(self):

        expected = {
            "tCKAVGmin": 625,
            "tCKAVGmax": 1600,
            "tAA": 13750,
            "tRAS": 32000,
            "tRC": 45750,
            "tRFC1": 550000,
            "tWR": 15000
        }

        for key, value in expected.items():

            with self.subTest(timing=key):

                self.assertEqual(
                    self.result["timings_ps"][key],
                    value
                )

    # 09. CAS latency
    def test_cas_latencies(self):

        self.assertEqual(
            self.result["cas_latencies"],
            [20, 22, 24]
        )

    # 10. Base CRC
    def test_base_crc_valid(self):

        self.assertTrue(
            self.result["base_crc"]["valid"]
        )

    # 11. Module CRC
    def test_module_crc_valid(self):

        self.assertTrue(
            self.result["module_crc"]["valid"]
        )

    # 12. Base CRC corruption
    def test_base_crc_corruption(self):

        spd = bytearray(self.spd)

        spd[24] ^= 1

        result = decode_spd(spd)

        self.assertFalse(
            result["base_crc"]["valid"]
        )

        self.assertTrue(
            result["module_crc"]["valid"]
        )

    # 13. Module CRC corruption
    def test_module_crc_corruption(self):

        spd = bytearray(self.spd)

        spd[130] ^= 1

        result = decode_spd(spd)

        self.assertFalse(
            result["module_crc"]["valid"]
        )

        self.assertTrue(
            result["base_crc"]["valid"]
        )

    # 14. Invalid SPD size
    def test_invalid_spd_size(self):

        for size in (0, 256, 511, 513):

            with self.subTest(size=size):

                with self.assertRaises(ValueError):

                    decode_spd(bytes(size))

    # 15. Invalid input type
    def test_invalid_input_type(self):

        with self.assertRaises(TypeError):

            decode_spd("invalid")

    # 16. Invalid memory type
    def test_invalid_memory_type(self):

        spd = bytearray(self.spd)

        spd[2] = 0x0B

        with self.assertRaises(ValueError):

            decode_spd(spd)

    # 17. Manufacturer verification
    def test_manufacturer(self):

        self.assertEqual(
            self.result["dram_manufacturer"]["name"],
            "Micron Technology"
        )

        self.assertTrue(
            self.result["dram_manufacturer"]["parity_valid"]
        )

    # 18. Manufacturing date
    def test_manufacturing_date(self):

        self.assertEqual(
            self.result["manufacturing_year"],
            2026
        )

        self.assertEqual(
            self.result["manufacturing_week"],
            50
        )

    # 19. Signed byte conversion
    def test_signed_byte(self):

        for raw, expected in (
            (0, 0),
            (127, 127),
            (128, -128),
            (255, -1)
        ):

            with self.subTest(raw=raw):

                self.assertEqual(
                    signed_byte(raw), expected
                )

    # 20. BCD conversion
    def test_decode_bcd(self):

        self.assertEqual(
            decode_bcd(0x26), 26
        )

        self.assertIsNone(
            decode_bcd(0xFA)
        )

    # 21. Complete byte dump
    def test_byte_dump(self):

        for offset, entry in enumerate(
            self.result["byte_dump"]
        ):

            with self.subTest(offset=offset):

                self.assertEqual(
                    entry["offset"], offset
                )

                self.assertEqual(
                    entry["hex"],
                    f"0x{self.spd[offset]:02X}"
                )

                self.assertEqual(
                    entry["binary"],
                    f"{self.spd[offset]:08b}"
                )

                self.assertEqual(
                    entry["decimal"],
                    self.spd[offset]
                )


if __name__ == "__main__":

    unittest.main(verbosity=2)   
 
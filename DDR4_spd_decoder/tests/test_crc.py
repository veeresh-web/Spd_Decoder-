"""Unit tests for DDR4 SPD CRC-16 verification."""

import unittest 

from binascii import crc_hqx

from spd_decoder_crc import ( 
    crc16,
    verify_crc,
    check_crc 
)  
 
from tests.fixture import sample

class TestCRC(unittest.TestCase):

    def test_crc_reference_vector(self):
        """Verify CRC-16/XMODEM reference value."""

        data = b"123456789"

        self.assertEqual(
            crc16(data), 0x31C3
        )

    def test_empty_data(self):
        """Verify CRC for empty data."""

        self.assertEqual(
            crc16(b""), 0x0000
        )

    def test_zero_data(self):
        """Verify CRC for zero-filled data."""

        data = bytes(126)

        self.assertEqual(
            crc16(data), 0x0000
        )

    def test_independent_crc_reference(self):
        """Compare against Python reference CRC."""

        data = bytes(range(256))

        expected = crc_hqx(
            data, 0x0000
        )

        actual = crc16(data)

        self.assertEqual(
            actual, expected
        )

    def test_base_crc_valid(self):
        """Verify base CRC: Bytes 0-125."""

        spd = sample()

        result = verify_crc(
            spd, 0, 126, 126
        )

        self.assertTrue(result["valid"])

        self.assertEqual(
            result["stored"],
            result["calculated"]
        )

    def test_base_crc_corruption(self):
        """Detect corrupted base configuration."""

        spd = bytearray(sample())

        # Corrupt Byte 4
        spd[4] ^= 0x01

        result = verify_crc(
            spd, 0, 126, 126
        )

        self.assertFalse(result["valid"])

    def test_module_crc_valid(self):
        """Verify module CRC: Bytes 128-253."""

        spd = sample()

        result = verify_crc(
            spd, 128, 254, 254
        )

        self.assertTrue(result["valid"])

        self.assertEqual(
            result["stored"],
            result["calculated"]
        )

    def test_module_crc_corruption(self):
        """Detect corrupted module-specific data."""

        spd = bytearray(sample())

        # Corrupt Byte 130
        spd[130] ^= 0x01

        result = verify_crc(
            spd, 128, 254, 254
        )

        self.assertFalse(result["valid"])

    def test_stored_crc_corruption(self):
        """Detect corruption at Byte 126."""

        spd = bytearray(sample())

        spd[126] ^= 0x01

        result = verify_crc(
            spd, 0, 126, 126
        )

        self.assertFalse(result["valid"])

    def test_stored_module_crc_corruption(self):
        """Detect corruption at Byte 254."""

        spd = bytearray(sample())

        spd[254] ^= 0x01

        result = verify_crc(
            spd, 128, 254, 254
        )

        self.assertFalse(result["valid"])

    def test_sample_data(self):
        """Verify synthetic SPD fixture."""

        spd = sample()

        self.assertEqual(len(spd), 512)

        self.assertEqual(spd[0], 0x23)

        self.assertEqual(spd[2], 0x0C)

        self.assertEqual(
            spd[3] & 0x0F,
            0x03
        )

    def test_complete_crc(self):
        """Verify both SPD CRC blocks."""

        spd = sample()

        result = check_crc(spd)

        self.assertTrue(
            result["base"]["valid"]
        )

        self.assertTrue(
            result["module"]["valid"]
        )

        self.assertTrue(result["valid"])

    def test_complete_crc_failure(self):
        """Detect overall base CRC failure."""

        spd = bytearray(sample())

        spd[4] ^= 0x01

        result = check_crc(spd)

        self.assertFalse(
            result["base"]["valid"]
        )

        self.assertTrue(
            result["module"]["valid"]
        )

        self.assertFalse(result["valid"])

    def test_complete_module_crc_failure(self):
        """Detect overall module CRC failure."""

        spd = bytearray(sample())

        spd[130] ^= 0x01

        result = check_crc(spd)

        self.assertTrue(
            result["base"]["valid"]
        )

        self.assertFalse(
            result["module"]["valid"]
        )

        self.assertFalse(result["valid"])

    def test_invalid_spd_size(self):
        """Reject invalid SPD binary sizes."""

        invalid_sizes = (
            0, 128, 256, 511, 513
        )

        for size in invalid_sizes:

            with self.subTest(size=size):

                with self.assertRaises(ValueError):

                    check_crc(bytes(size)) 

    def test_invalid_crc_offset(self):
        """Reject incorrect CRC storage offsets."""

        invalid_offsets = (
            -1, 511, 512
        )

        for offset in invalid_offsets:

            with self.subTest(offset=offset):

                with self.assertRaises(ValueError):

                    verify_crc(
                        bytes(512),
                        0,
                        126,
                        offset
                    )

    def test_invalid_crc_range(self):
        """Reject incorrect CRC data ranges."""

        invalid_ranges = (
            (-1, 126),
            (126, 0),
            (0, 513),
            (0, 0)
        )

        for start, end in invalid_ranges:

            with self.subTest(
                start=start,
                end=end
            ):

                with self.assertRaises(ValueError):

                    verify_crc(
                        bytes(512),
                        start,
                        end,
                        126
                    )

    def test_unprotected_byte(self):
        """Check CRC coverage outside both blocks."""

        spd = bytearray(sample())

        # Byte 300 is outside both CRC blocks
        spd[300] ^= 0x01

        result = check_crc(spd)

        self.assertTrue(result["valid"])

if __name__ == "__main__":

    unittest.main(verbosity=2) 
 
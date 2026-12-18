"""Unit tests for JEDEC JEP106 manufacturer identification."""

import unittest

from spd_decoder_jep106 import (  
    odd_parity,
    decode_manufacturer
)   

class TestJEP106(unittest.TestCase): 

    def test_valid_odd_parity(self):
        """Verify valid odd-parity bytes."""

        self.assertTrue(odd_parity(0x80))
        self.assertTrue(odd_parity(0x2C))
        self.assertTrue(odd_parity(0x01))
        self.assertTrue(odd_parity(0xCE))

    def test_invalid_odd_parity(self):
        """Detect invalid odd parity."""

        self.assertFalse(odd_parity(0x00))
        self.assertFalse(odd_parity(0xFF))
        self.assertFalse(odd_parity(0x03))
        self.assertFalse(odd_parity(0xAC))

    def test_micron_manufacturer(self):
        """Decode Micron manufacturer ID."""

        result = decode_manufacturer(0x80, 0x2C)

        self.assertEqual(
            result["name"],
            "Micron Technology"
        )

        self.assertEqual(
            result["continuation"], 0
        )

        self.assertEqual(
            result["manufacturer_code"], 0x2C
        )

        self.assertTrue(result["parity_valid"])
        self.assertTrue(result["code_valid"])

    def test_samsung_manufacturer(self):
        """Decode Samsung manufacturer ID."""

        result = decode_manufacturer(0x80, 0xCE)

        self.assertEqual(
            result["name"], "Samsung"
        )

        self.assertEqual(
            result["manufacturer_code"], 0x4E 
        )

        self.assertTrue(result["parity_valid"])

    def test_hynix_manufacturer(self):
        """Decode SK hynix manufacturer ID."""

        result = decode_manufacturer(0x80, 0xAD)

        self.assertEqual(
            result["name"], "SK hynix"
        )

        self.assertEqual(
            result["manufacturer_code"], 0x2D
        )

        self.assertTrue(result["parity_valid"])

    def test_invalid_first_byte_parity(self):
        """Detect invalid continuation-byte parity."""

        result = decode_manufacturer(0x00, 0x2C)

        self.assertFalse(result["first_parity"])
        self.assertFalse(result["parity_valid"])

    def test_invalid_second_byte_parity(self):
        """Detect invalid manufacturer-byte parity."""

        result = decode_manufacturer(0x80, 0xAC)

        self.assertFalse(result["second_parity"])
        self.assertFalse(result["parity_valid"])

    def test_invalid_manufacturer_code_zero(self):
        """Reject reserved manufacturer code zero."""

        result = decode_manufacturer(0x80, 0x80)

        self.assertFalse(result["code_valid"])

    def test_reserved_manufacturer_code(self):
        """Reject manufacturer code 0x7F."""

        result = decode_manufacturer(0x80, 0x7F)

        self.assertFalse(result["code_valid"])

    def test_unknown_manufacturer(self):
        """Handle codes missing from the local table."""

        result = decode_manufacturer(0x80, 0x01)

        self.assertEqual(
            result["name"],
            "Unknown Manufacturer"
        )

        self.assertTrue(result["parity_valid"])
        self.assertTrue(result["code_valid"])

    def test_continuation_count(self):
        """Verify continuation count extraction."""

        result = decode_manufacturer(0x01, 0x2C)

        self.assertEqual(
            result["continuation"], 1
        )

        self.assertEqual(result["bank"], 2)

        self.assertTrue(result["parity_valid"])

    def test_out_of_range_value(self):
        """Reject values outside eight-bit range."""

        with self.assertRaises(ValueError):
            odd_parity(256)

        with self.assertRaises(ValueError):
            odd_parity(-1)

if __name__ == "__main__":
    unittest.main(verbosity=2) 
  
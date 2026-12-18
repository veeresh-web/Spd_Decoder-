"""JEDEC JEP106 manufacturer identification."""

from spd_decoder_constants import MANUFACTURERS  

def validate_byte(value: int) -> None:
    """Validate an unsigned 8-bit integer."""

    if not isinstance(value, int):
        raise TypeError(
            "Expected an integer value"
        )

    if not 0 <= value <= 255:
        raise ValueError(
            "Expected an 8-bit value (0-255)"
        )

def odd_parity(value: int) -> bool:
    """Verify odd parity of an 8-bit value."""

    validate_byte(value)

    return value.bit_count() % 2 == 1


def check_odd_parity(value: int) -> bool:
    """Compatibility function for parity checking."""

    return odd_parity(value)


def decode_manufacturer(
    first_byte: int,
    second_byte: int
) -> dict: 

    validate_byte(first_byte)
    validate_byte(second_byte)

    continuation = first_byte & 0x7F

    manufacturer_code = second_byte & 0x7F 

    first_parity = odd_parity(first_byte)
    second_parity = odd_parity(second_byte)

    parity_valid = (
        first_parity and second_parity
    )

    # Step 5: Validate manufacturer code
    code_valid = (
        manufacturer_code not in (0x00, 0x7F)
    )

    # Step 6: Manufacturer identification
    if not parity_valid:

        name = "Invalid Parity"

    elif not code_valid:

        name = "Invalid Manufacturer Code"

    else:

        name = MANUFACTURERS.get(
            (continuation, manufacturer_code),
            "Unknown Manufacturer"
        )

    # Step 7: Return decoded information
    return {
        "name": name,

        "continuation": continuation,

        "bank": continuation + 1,

        "manufacturer_code": manufacturer_code,

        "raw_id": (
            f"{first_byte:02X} "
            f"{second_byte:02X}"
        ),

        "first_parity": first_parity,

        "second_parity": second_parity,

        "parity_valid": parity_valid,

        "code_valid": code_valid,

        "manufacturer_known": (
            parity_valid
            and code_valid
            and (continuation, manufacturer_code)
            in MANUFACTURERS
        )
    }

if __name__ == "__main__":

    print("JEDEC JEP106 MANUFACTURER DECODER")
    print("-" * 45)

    result = decode_manufacturer(
        0x80,
        0x2C
    )

    for key, value in result.items():
        print(f"{key}: {value}")

    # Micron manufacturer self-test
    assert result["name"] == "Micron Technology"
    assert result["parity_valid"]
    assert result["code_valid"]

    print("-" * 45)
    print("JEP106 SELF TEST: PASS") 
  
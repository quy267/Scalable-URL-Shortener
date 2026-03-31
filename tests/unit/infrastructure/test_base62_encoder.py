"""Unit tests for Base62 encoder/decoder."""

import pytest

from src.infrastructure.encoding.base62_encoder import ALPHABET, decode, encode


class TestBase62Encode:
    def test_encode_zero(self):
        assert encode(0) == ALPHABET[0]

    def test_encode_last_char(self):
        assert encode(61) == ALPHABET[61]

    def test_encode_base_value(self):
        result = encode(62)
        assert len(result) == 2

    def test_encode_large_number(self):
        result = encode(1_000_000)
        assert len(result) > 0
        assert all(c in ALPHABET for c in result)

    def test_encode_negative_raises(self):
        with pytest.raises(ValueError, match="negative"):
            encode(-1)


class TestBase62Decode:
    def test_decode_first_char(self):
        assert decode(ALPHABET[0]) == 0

    def test_decode_last_char(self):
        assert decode(ALPHABET[61]) == 61

    def test_decode_empty_raises(self):
        with pytest.raises(ValueError, match="empty"):
            decode("")


class TestBase62RoundTrip:
    @pytest.mark.parametrize("num", [0, 1, 61, 62, 100, 999, 10_000, 1_000_000, 999_999_999])
    def test_round_trip(self, num):
        assert decode(encode(num)) == num

    def test_sequential_values_produce_unique_codes(self):
        codes = [encode(i) for i in range(1000)]
        assert len(set(codes)) == 1000

# Test for: sample_code.py
import unittest
from sample_code import function_one

class TestSampleCode(unittest.TestCase):

    def test_function_one_basic(self):
        """Test that function_one returns the correct sum."""
        self.assertEqual(function_one(2, 3), 5)

    def test_function_one_negative(self):
        """Test function_one with negative numbers."""
        self.assertEqual(function_one(-1, -1), -2)
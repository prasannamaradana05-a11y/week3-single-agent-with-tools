
import unittest

from src.tools import calculator, count_words, get_current_datetime


class ToolTests(unittest.TestCase):

    def test_calculator_precedence_and_parentheses(self):
        self.assertEqual(calculator("(12 + 8) * 3"), "60")

    def test_calculator_division_by_zero(self):
        self.assertTrue(calculator("10 / 0").startswith("Error:"))

    def test_calculator_rejects_python_execution(self):
        self.assertTrue(
            calculator("__import__('os').system('echo unsafe')").startswith("Error:")
        )

    def test_calculator_empty_input(self):
        self.assertTrue(calculator("").startswith("Error:"))

    def test_calculator_rejects_boolean(self):
        self.assertTrue(calculator("True").startswith("Error:"))

    def test_calculator_rejects_large_number(self):
        self.assertTrue(calculator("10 ** 11").startswith("Error:"))

    def test_calculator_rejects_unsupported_function(self):
        self.assertTrue(calculator("abs(-5)").startswith("Error:"))

    def test_count_words(self):
        self.assertEqual(count_words("One two  three"), "3")

    def test_count_words_empty(self):
        self.assertEqual(count_words("   "), "0")

    def test_datetime_is_iso_like(self):
        value = get_current_datetime()
        self.assertIn("T", value)
        self.assertTrue(
            value.endswith("+00:00") or "+" in value or value.endswith("Z")
        )


if __name__ == "__main__":
    unittest.main()

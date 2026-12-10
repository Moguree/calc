"""Unit tests for the BMI (ИМТ) calculator."""

import io
import tkinter as tk
import unittest
from unittest.mock import patch

from bmi import calculate_bmi, evaluate_bmi, get_bmi_category, parse_positive_float
from gui import BmiCalculatorApp
from main import run_cli


class TestBmiLogic(unittest.TestCase):
    def test_calculate_bmi_standard_values(self) -> None:
        self.assertEqual(calculate_bmi(70, 175), 22.86)
        self.assertEqual(calculate_bmi(50, 160), 19.53)
        self.assertEqual(calculate_bmi(90.5, 180), 27.93)

    def test_bmi_categories_all_thresholds(self) -> None:
        self.assertEqual(get_bmi_category(15.99), "Выраженный дефицит массы тела")
        self.assertEqual(get_bmi_category(16.0), "Недостаточная масса тела (дефицит)")
        self.assertEqual(get_bmi_category(18.49), "Недостаточная масса тела (дефицит)")
        self.assertEqual(get_bmi_category(18.5), "Нормальная масса тела")
        self.assertEqual(get_bmi_category(24.99), "Нормальная масса тела")
        self.assertEqual(get_bmi_category(25.0), "Избыточная масса тела (предожирение)")
        self.assertEqual(get_bmi_category(29.99), "Избыточная масса тела (предожирение)")
        self.assertEqual(get_bmi_category(30.0), "Ожирение I степени")
        self.assertEqual(get_bmi_category(34.99), "Ожирение I степени")
        self.assertEqual(get_bmi_category(35.0), "Ожирение II степени")
        self.assertEqual(get_bmi_category(39.99), "Ожирение II степени")
        self.assertEqual(get_bmi_category(40.0), "Ожирение III степени")

    def test_parse_positive_float_comma_and_dot(self) -> None:
        self.assertEqual(parse_positive_float("70.5", "Вес"), 70.5)
        self.assertEqual(parse_positive_float(" 70,5 ", "Вес"), 70.5)

    def test_invalid_inputs_raise_value_error(self) -> None:
        for bad in ("", "   ", "abc", "-10", "0", "nan", "inf", "-inf"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    parse_positive_float(bad, "Вес")

        with self.assertRaises(ValueError):
            calculate_bmi(0, 175)
        with self.assertRaises(ValueError):
            calculate_bmi(70, -175)
        with self.assertRaises(ValueError):
            calculate_bmi(700, 175)
        with self.assertRaises(ValueError):
            calculate_bmi(70, 20)

    def test_evaluate_bmi_returns_metadata(self) -> None:
        result = evaluate_bmi(70, 175)
        self.assertEqual(result.bmi, 22.86)
        self.assertEqual(result.category, "Нормальная масса тела")
        self.assertTrue(result.color.startswith("#"))
        self.assertTrue(len(result.advice) > 0)


class TestCliAndGui(unittest.TestCase):
    def test_cli_handles_invalid_input_then_calculates(self) -> None:
        inputs = iter(["abc", "-5", "70", "175", "н"])
        output = io.StringIO()
        with patch("builtins.input", side_effect=inputs), patch("sys.stdout", output):
            run_cli()

        text = output.getvalue()
        self.assertIn("Ошибка:", text)
        self.assertIn("Ваш ИМТ: 22.86", text)
        self.assertIn("Нормальная масса тела", text)

    def test_gui_calculate_invalid_and_reset(self) -> None:
        root = tk.Tk()
        root.withdraw()
        try:
            app = BmiCalculatorApp(root)

            # Invalid input shows error and keeps placeholder result
            app.weight_var.set("abc")
            app.height_var.set("175")
            app.calculate()
            self.assertNotEqual(app.error_label.cget("text"), "")
            self.assertEqual(app.bmi_value_label.cget("text"), "—")

            # Valid input updates BMI and category
            app.weight_var.set("70")
            app.height_var.set("175")
            app.calculate()
            self.assertEqual(app.error_label.cget("text"), "")
            self.assertEqual(app.bmi_value_label.cget("text"), "22.86")
            self.assertEqual(app.category_badge.cget("text"), "Нормальная масса тела")

            # Reset clears fields and result
            app.reset()
            self.assertEqual(app.weight_var.get(), "")
            self.assertEqual(app.height_var.get(), "")
            self.assertEqual(app.bmi_value_label.cget("text"), "—")
            self.assertEqual(app.category_badge.cget("text"), "Введите данные")
        finally:
            root.destroy()


if __name__ == "__main__":
    unittest.main()

"""Core logic for calculating Body Mass Index (BMI / ИМТ)."""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class BmiResult:
    """Result of a BMI calculation with category and display metadata."""

    bmi: float
    category: str
    color: str
    advice: str


def parse_positive_float(raw_value: str, field_name: str) -> float:
    """Parse a user-supplied numeric string into a finite positive float.

    Accepts both dot and comma as decimal separators.
    """
    cleaned = raw_value.strip().replace(",", ".")
    if not cleaned:
        raise ValueError(f"Поле «{field_name}» не должно быть пустым.")

    try:
        value = float(cleaned)
    except ValueError as exc:
        raise ValueError(
            f"Поле «{field_name}» должно содержать число (например: 70.5)."
        ) from exc

    if not math.isfinite(value):
        raise ValueError(f"Поле «{field_name}» должно быть конечным числом.")

    if value <= 0:
        raise ValueError(f"Значение поля «{field_name}» должно быть больше нуля.")

    return value


def validate_measurements(weight_kg: float, height_cm: float) -> None:
    """Validate weight (kg) and height (cm) against realistic bounds."""
    if not math.isfinite(weight_kg) or weight_kg <= 0:
        raise ValueError("Вес должен быть положительным числом.")
    if not math.isfinite(height_cm) or height_cm <= 0:
        raise ValueError("Рост должен быть положительным числом.")
    if weight_kg > 500:
        raise ValueError("Введите реалистичный вес (до 500 кг).")
    if height_cm < 30 or height_cm > 300:
        raise ValueError("Введите реалистичный рост (от 30 до 300 см).")


def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    """Calculate BMI = weight_kg / (height_m ** 2), rounded to 2 decimal places."""
    validate_measurements(weight_kg, height_cm)
    height_m = height_cm / 100.0
    bmi = weight_kg / (height_m ** 2)
    return round(bmi, 2)


def get_bmi_category(bmi: float) -> str:
    """Determine the WHO BMI category using conditional statements."""
    if bmi < 16.0:
        return "Выраженный дефицит массы тела"
    elif bmi < 18.5:
        return "Недостаточная масса тела (дефицит)"
    elif bmi < 25.0:
        return "Нормальная масса тела"
    elif bmi < 30.0:
        return "Избыточная масса тела (предожирение)"
    elif bmi < 35.0:
        return "Ожирение I степени"
    elif bmi < 40.0:
        return "Ожирение II степени"
    else:
        return "Ожирение III степени"


def evaluate_bmi(weight_kg: float, height_cm: float) -> BmiResult:
    """Calculate BMI and return full classification metadata."""
    bmi = calculate_bmi(weight_kg, height_cm)
    category = get_bmi_category(bmi)

    if bmi < 16.0:
        color = "#2563EB"
        advice = "Рекомендуется консультация врача для оценки состояния питания."
    elif bmi < 18.5:
        color = "#0284C7"
        advice = "Стоит обратить внимание на сбалансированное питание и режим."
    elif bmi < 25.0:
        color = "#16A34A"
        advice = "Отличный показатель! Вес находится в пределах нормы."
    elif bmi < 30.0:
        color = "#D97706"
        advice = "Полезны регулярная физическая активность и контроль рациона."
    elif bmi < 35.0:
        color = "#EA580C"
        advice = "Рекомендуется пересмотреть образ жизни и проконсультироваться со специалистом."
    elif bmi < 40.0:
        color = "#DC2626"
        advice = "Желательно обратиться к врачу для составления безопасной программы коррекции веса."
    else:
        color = "#991B1B"
        advice = "Необходима консультация врача для комплексной оценки здоровья."

    return BmiResult(bmi=bmi, category=category, color=color, advice=advice)

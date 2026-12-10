"""Console interface for the BMI (ИМТ) calculator."""

from bmi import evaluate_bmi, parse_positive_float


def prompt_measurement(prompt_text: str, field_name: str) -> float:
    """Prompt the user until a valid positive float is entered."""
    while True:
        raw_value = input(prompt_text)
        try:
            return parse_positive_float(raw_value, field_name)
        except ValueError as error:
            print(f"Ошибка: {error}")


def run_cli() -> None:
    """Run an interactive console BMI calculation session."""
    print("=== Калькулятор индекса массы тела (ИМТ) ===")

    while True:
        try:
            weight_kg = prompt_measurement("Введите ваш вес (кг): ", "Вес")
            height_cm = prompt_measurement("Введите ваш рост (см): ", "Рост")
            result = evaluate_bmi(weight_kg, height_cm)
        except ValueError as error:
            print(f"Ошибка: {error}\nПопробуйте ввести данные заново.\n")
            continue
        except (EOFError, KeyboardInterrupt):
            print("\nРабота программы завершена.")
            return

        print("\n--- Результат ---")
        print(f"Ваш ИМТ: {result.bmi:.2f}")
        print(f"Категория: {result.category}")
        print(f"Рекомендация: {result.advice}\n")

        try:
            again = input("Рассчитать ещё раз? (д/н): ").strip().lower()
        except (EOFError, KeyboardInterrupt):
            print("\nРабота программы завершена.")
            return

        if again not in ("д", "да", "y", "yes"):
            print("До свидания!")
            return


if __name__ == "__main__":
    run_cli()

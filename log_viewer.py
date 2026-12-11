import argparse
from pathlib import Path

# Фільтрація журналу подій
def filter_logs(level=None, user=None, date=None):
    log_file = Path("security.log")

    if not log_file.exists():
        print("Журнал подій ще не створено")
        return

    count = 0

    with log_file.open("r", encoding="utf-8") as file:
        for line in file:
            if level and f" {level.upper()} " not in line:
                continue

            if user and repr(user) not in line:
                continue

            if date and not line.startswith(date):
                continue

            print(line.strip())
            count += 1

    print(f"\nЗнайдено записів: {count}")

# Параметри пошуку
if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Перегляд журналу безпеки"
    )

    parser.add_argument(
        "--level",
        choices=["INFO", "WARNING", "ERROR"],
        help="Тип події"
    )

    parser.add_argument(
        "--user",
        help="Ім'я користувача"
    )

    parser.add_argument(
        "--date",
        help="Дата або час події"
    )

    args = parser.parse_args()

    filter_logs(
        level=args.level,
        user=args.user,
        date=args.date
    )

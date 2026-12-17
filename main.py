"""Запуск консольного поиска информации о стране."""

import json

import requests

from country_info import find_country


def main() -> None:
    print("Поиск страны. Для выхода введите exit.")
    while True:
        name = input("Введите название страны: ").strip()
        if name.casefold() == "exit":
            print("Выход из программы.")
            break
        if not name:
            print("Введите название страны.")
            continue

        try:
            country = find_country(name)
            if country is None:
                print("Страна не найдена.")
                continue
            print(json.dumps(country, ensure_ascii=False, indent=2))
        except requests.RequestException as error:
            print(f"Ошибка запроса: {error}")
        except (ValueError, KeyError) as error:
            print(f"Не удалось обработать ответ API: {error}")


if __name__ == "__main__":
    main()

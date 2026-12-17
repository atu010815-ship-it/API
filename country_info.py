"""Цветной вывод подробной информации о стране из countries.dev."""

import requests
from colorama import Fore, Style, init


BASE_URL = "https://countries.dev"
TIMEOUT_SECONDS = 10
init(autoreset=True)


def _get_full_country(country_code: str) -> dict:
    response = requests.get(
        f"{BASE_URL}/alpha/{country_code}",
        params={"full": "true"},
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    return response.json()


def _nested_strings(value):
    if isinstance(value, str):
        yield value
    elif isinstance(value, dict):
        for nested_value in value.values():
            yield from _nested_strings(nested_value)
    elif isinstance(value, list):
        for nested_value in value:
            yield from _nested_strings(nested_value)


def find_country(name: str) -> dict | None:
    """Ищет страну по английскому или переведённому названию."""
    response = requests.get(
        f"{BASE_URL}/countries",
        params={"fields": "name,alpha2Code,translations,altSpellings"},
        timeout=TIMEOUT_SECONDS,
    )
    response.raise_for_status()
    target = name.strip().casefold()

    for country in response.json():
        names = list(_nested_strings(country.get("name", "")))
        names.extend(_nested_strings(country.get("translations") or {}))
        names.extend(_nested_strings(country.get("altSpellings", [])))
        names.extend(_nested_strings(country.get("alpha2Code", "")))
        if any(candidate.casefold() == target for candidate in names):
            return _get_full_country(country["alpha2Code"])

    # Резервный поиск позволяет распознать русские названия, которых нет
    # в переводах countries.dev.
    geocoded = requests.get(
        "https://nominatim.openstreetmap.org/search",
        params={
            "q": name,
            "format": "jsonv2",
            "featuretype": "country",
            "addressdetails": 1,
            "limit": 1,
        },
        headers={"User-Agent": "countries-console-test/1.0"},
        timeout=TIMEOUT_SECONDS,
    )
    geocoded.raise_for_status()
    places = geocoded.json()
    if not places:
        return None

    code = places[0].get("address", {}).get("country_code", "").upper()
    if not code:
        return None
    return _get_full_country(code)


def _format_list(values, field: str) -> str:
    if not values:
        return "Не указано"
    if isinstance(values[0], dict):
        return ", ".join(str(item.get(field, "")) for item in values if item.get(field))
    return ", ".join(str(value) for value in values)


def print_country(country: dict) -> None:
    """Красиво печатает доступные поля страны."""
    title = country.get("name", "Страна")
    print(f"\n{Fore.CYAN}{Style.BRIGHT}{'═' * 48}")
    print(f"  {title} {country.get('flag', '')}")
    print(f"{'═' * 48}{Style.RESET_ALL}")

    details = [
        ("Столица", country.get("capital")),
        ("Регион", country.get("region")),
        ("Субрегион", country.get("subregion")),
        ("Код", country.get("alpha2Code")),
        ("Население", f"{country['population']:,}" if country.get("population") else None),
        ("Площадь", f"{country['area']:,} км²" if country.get("area") else None),
        ("Валюта", _format_list(country.get("currencies", []), "name")),
        ("Языки", _format_list(country.get("languages", []), "name")),
        ("Телефонный код", _format_list(country.get("callingCodes", []), "")),
        ("Часовые пояса", _format_list(country.get("timezones", []), "")),
    ]
    for label, value in details:
        print(f"{Fore.YELLOW}{label:<18}{Style.RESET_ALL} {value or 'Не указано'}")
    print()


def main() -> None:
    print(f"{Fore.GREEN}{Style.BRIGHT}Поиск информации о стране{Style.RESET_ALL}")
    while True:
        name = input("Введите страну или exit для выхода: ").strip()
        if name.casefold() == "exit":
            print("Выход из программы.")
            break
        if not name:
            print(f"{Fore.RED}Название страны не введено.{Style.RESET_ALL}")
            continue

        try:
            country = find_country(name)
            if country is None:
                print(f"{Fore.RED}Страна не найдена.{Style.RESET_ALL}")
                continue
            print_country(country)
        except requests.RequestException as error:
            print(f"{Fore.RED}Ошибка запроса: {error}{Style.RESET_ALL}")
        except (ValueError, KeyError) as error:
            print(f"{Fore.RED}Не удалось обработать ответ API: {error}{Style.RESET_ALL}")


if __name__ == "__main__":
    main()

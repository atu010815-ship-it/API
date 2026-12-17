# Поиск информации о странах

Консольное приложение получает сведения о странах через API [countries.dev](https://countries.dev/). Введите название страны на русском или английском языке.

## Установка

Требуется Python 3.10 или новее.

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Запуск

Для вывода результата в JSON:

```powershell
python main.py
```

Для цветного вывода:

```powershell
python country_info.py
```

В обоих режимах введите название страны. Для завершения введите `exit`.

Приложение ищет страны в countries.dev. Если русское название отсутствует среди переводов API, используется резервный поиск через OpenStreetMap Nominatim. Для поиска нужен доступ к интернету.

## Файлы

- `main.py` — поиск страны с выводом результата в JSON.
- `country_info.py` — поиск страны с цветным форматированием в консоли.
- `requirements.txt` — зависимости (`requests`, `colorama`).

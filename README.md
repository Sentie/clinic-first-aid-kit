# Модуль «Аптечка відділення» (Варіант 2)

Практикум №4 з дисципліни **«Принципи побудови програмних систем»**.

## Опис предметної області та бізнес-правила

Модуль моделює облік лікарських засобів в аптечці медичного відділення з контролем термінів придатності за стратегією **FEFO** (*First-Expired, First-Out* — першою видається придатна упаковка з найближчим терміном придатності).

- **Основне правило:** *Прострочена упаковка не видається* (`current_date > expiration_date`). У день закінчення терміну придатності (`current_date == expiration_date`) упаковка ще вважається придатною до використання.
- **Підтримувані юз-кейси:**
  1. **Додати упаковку** (`FirstAidKit.add_package`) — реєстрація нової упаковки препарату із зазначенням терміну придатності та кількості одиниць.
  2. **Видати препарат з упаковки з найближчим терміном придатності** (`FirstAidKit.dispense`) — автоматичний вибір придатної упаковки з найменшою датою `expiration_date` та списання потрібної кількості одиниць; генерація винятку `ExpiredPackageError`, якщо всі наявні упаковки прострочені.
  3. **Показати прострочені упаковки** (`FirstAidKit.get_expired_packages`) — формування відсортованого списку упаковок, термін придатності яких минув станом на передану дату `current_date`.

## UML-діаграма класів

```mermaid
classDiagram
    class Medication {
        +name: str
        +active_substance: str
        +dosage_form: str
        +__post_init__() None
    }

    class MedicationPackage {
        +package_id: str
        +medication: Medication
        +expiration_date: date
        +quantity: int
        +is_expired(current_date: date) bool
        +take(amount: int) None
    }

    class FirstAidKit {
        +department: str
        -_packages: list~MedicationPackage~
        +packages: list~MedicationPackage~
        +add_package(package: MedicationPackage) None
        +dispense(medication_name: str, amount: int, current_date: date) MedicationPackage
        +get_expired_packages(current_date: date) list~MedicationPackage~
    }

    class ExpiredPackageError {
        <<exception>>
    }

    FirstAidKit "1" o-- "*" MedicationPackage : містить
    MedicationPackage "*" --> "1" Medication : описує препарат
    FirstAidKit ..> ExpiredPackageError : генерує при простроченні
```

## Структура проєкту

```text
├── first_aid_kit/
│   ├── __init__.py       # Публічний інтерфейс пакета
│   ├── exceptions.py     # Ієрархія доменних винятків
│   ├── models.py         # Класи Medication та MedicationPackage
│   └── kit.py            # Клас FirstAidKit (бізнес-логіка юз-кейсів)
├── tests/
│   └── test_first_aid_kit.py  # Unit-тести на pytest (8 тестів)
├── docs/
│   └── uml_class_diagram.png  # Растрова UML-діаграма класів
├── main.py               # Демонстрація трьох юз-кейсів та порушення правила
└── README.md             # Документація проєкту
```

## Запуск демонстрації та тестів

Проєкт реалізовано на **Python 3** виключно засобами стандартної бібліотеки (для тестів використовується `pytest`).

```bash
# Запуск демонстраційного сценарію
python main.py

# Запуск модульних тестів
pytest -v
```

## Організація командної роботи в GitHub

1. **Етап 1 (`main`):** проєктування UML-діаграми класів, ініціалізація репозиторію та створення `README.md`.
2. **Етап 2 (`main`):** реалізація пакета `first_aid_kit/` та демонстраційного скрипту `main.py`.
3. **Етап 3 (`feature/unit-tests` -> Pull Request у `main`):** розробка набору unit-тестів у `tests/test_first_aid_kit.py` в окремій гілці та злиття через Pull Request після проходження перевірок.

## CI

Для автоматичної перевірки якості коду та збирання контейнера налаштовано конвеєр безперервної інтеграції **GitHub Actions** (`.github/workflows/ci.yml`), який запускається при кожному `push` або `pull_request` у гілку `main`.

Конвеєр складається з двох послідовних стадій:

1. **`test`** — розгортає середовище Python, встановлює `pytest` та запускає модульні тести (`pytest -v`).
2. **`build`** (`needs: test`) — виконується лише після успішного проходження всіх тестів; збирає Docker-образ із `Dockerfile` (без тестів і службових файлів завдяки `.dockerignore`) та виконує його одноразовий запуск (`docker run --rm`).

### Локальне збирання та запуск у Docker

```bash
# Збирання образу
docker build -t clinic-first-aid-kit .

# Одноразовий запуск контейнера
docker run --rm clinic-first-aid-kit
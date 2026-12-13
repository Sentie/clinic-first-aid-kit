"""Unit-тести для модуля «Аптечка відділення» (Варіант 2)."""

from datetime import date, timedelta
import pytest

from first_aid_kit import (
    ExpiredPackageError,
    FirstAidKit,
    InsufficientStockError,
    Medication,
    MedicationNotFoundError,
    MedicationPackage,
)


def test_add_package_use_case() -> None:
    """Тест юз-кейсу 1: додавання упаковки препарату до аптечки."""
    kit = FirstAidKit("Хірургічне відділення")
    med = Medication("Парацетамол", "Paracetamolum", "таблетки 500 мг")
    pkg = MedicationPackage("PKG-001", med, date(2027, 6, 1), 20)

    kit.add_package(pkg)

    assert len(kit.packages) == 1
    assert kit.packages[0].package_id == "PKG-001"
    assert kit.packages[0].medication.name == "Парацетамол"
    assert kit.packages[0].quantity == 20


def test_dispense_earliest_valid_package_use_case() -> None:
    """Тест юз-кейсу 2: видача з упаковки з найближчим терміном придатності (FEFO)."""
    kit = FirstAidKit("Терапевтичне відділення")
    med = Medication("Амоксицилін", "Amoxicillinum", "капсули 500 мг")
    today = date(2026, 12, 13)

    expired_pkg = MedicationPackage("PKG-EXP", med, date(2026, 12, 1), 10)
    later_pkg = MedicationPackage("PKG-LATER", med, date(2027, 8, 10), 15)
    earliest_valid_pkg = MedicationPackage("PKG-SOON", med, date(2027, 2, 15), 12)

    kit.add_package(expired_pkg)
    kit.add_package(later_pkg)
    kit.add_package(earliest_valid_pkg)

    used_pkg = kit.dispense("Амоксицилін", amount=5, current_date=today)

    assert used_pkg.package_id == "PKG-SOON"
    assert used_pkg.quantity == 7
    assert later_pkg.quantity == 15
    assert expired_pkg.quantity == 10


def test_get_expired_packages_use_case() -> None:
    """Тест юз-кейсу 3: отримання списку всіх прострочених упаковок."""
    kit = FirstAidKit("Кардіологічне відділення")
    med_a = Medication("Аспірин", "Acidum acetylsalicylicum", "таблетки 100 мг")
    med_b = Medication("Цефтріаксон", "Ceftriaxonum", "флакон 1.0 г")
    today = date(2026, 12, 13)

    pkg_expired_1 = MedicationPackage("PKG-01", med_a, date(2026, 10, 15), 30)
    pkg_valid = MedicationPackage("PKG-02", med_a, date(2027, 3, 20), 25)
    pkg_expired_2 = MedicationPackage("PKG-03", med_b, date(2026, 12, 12), 4)

    kit.add_package(pkg_expired_1)
    kit.add_package(pkg_valid)
    kit.add_package(pkg_expired_2)

    expired = kit.get_expired_packages(today)

    assert [p.package_id for p in expired] == ["PKG-01", "PKG-03"]


def test_dispense_expired_package_raises_error() -> None:
    """Тест порушення правила: прострочена упаковка не видається (pytest.raises)."""
    kit = FirstAidKit("Інфекційне відділення")
    med = Medication("Цефтріаксон", "Ceftriaxonum", "флакон 1.0 г")
    expired_pkg = MedicationPackage("PKG-99", med, date(2026, 12, 10), 5)
    kit.add_package(expired_pkg)

    with pytest.raises(ExpiredPackageError):
        kit.dispense("Цефтріаксон", amount=1, current_date=date(2026, 12, 13))

    # Перевіряємо, що залишок у простроченій упаковці не змінився
    assert expired_pkg.quantity == 5


def test_boundary_exact_expiration_date_is_valid() -> None:
    """Тест граничного значення (рівно в день закінчення терміну придатності): видача дозволена."""
    kit = FirstAidKit("Приймальне відділення")
    med = Medication("Ібупрофен", "Ibuprofenum", "таблетки 200 мг")
    exp_date = date(2026, 12, 13)
    pkg = MedicationPackage("PKG-BOUNDARY", med, exp_date, 10)
    kit.add_package(pkg)

    dispensed = kit.dispense("Ібупрофен", amount=2, current_date=exp_date)

    assert dispensed.package_id == "PKG-BOUNDARY"
    assert dispensed.quantity == 8
    assert kit.get_expired_packages(exp_date) == []


def test_boundary_one_day_past_expiration_is_rejected() -> None:
    """Тест граничного значення (+1 день після терміну придатності): видача блокується."""
    kit = FirstAidKit("Приймальне відділення")
    med = Medication("Ібупрофен", "Ibuprofenum", "таблетки 200 мг")
    exp_date = date(2026, 12, 13)
    pkg = MedicationPackage("PKG-BOUNDARY", med, exp_date, 10)
    kit.add_package(pkg)

    next_day = exp_date + timedelta(days=1)

    with pytest.raises(ExpiredPackageError):
        kit.dispense("Ібупрофен", amount=1, current_date=next_day)


def test_dispense_insufficient_stock_raises_error() -> None:
    """Додатковий тест: помилка при запиті кількості, що перевищує залишок в упаковці."""
    kit = FirstAidKit("Неврологічне відділення")
    med = Medication("Но-шпа", "Drotaverinum", "таблетки 40 мг")
    pkg = MedicationPackage("PKG-50", med, date(2027, 4, 1), 3)
    kit.add_package(pkg)

    with pytest.raises(InsufficientStockError):
        kit.dispense("Но-шпа", amount=5, current_date=date(2026, 12, 13))


def test_dispense_unknown_medication_raises_error() -> None:
    """Додатковий тест: помилка при запиті відсутнього в аптечці препарату."""
    kit = FirstAidKit("Офтальмологічне відділення")

    with pytest.raises(MedicationNotFoundError):
        kit.dispense("Атропін", amount=1, current_date=date(2026, 12, 13))
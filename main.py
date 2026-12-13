"""Демонстраційний сценарій роботи модуля «Аптечка відділення» (Варіант 2)."""

from datetime import date

from first_aid_kit import (
    ExpiredPackageError,
    FirstAidKit,
    Medication,
    MedicationPackage,
)


def main() -> None:
    current_date = date(2026, 12, 13)
    kit = FirstAidKit(department="Терапевтичне відділення №1")

    print("=" * 72)
    print(f"АПТЕЧКА ВІДДІЛЕННЯ: {kit.department}")
    print(f"Поточна дата перевірки: {current_date.isoformat()}")
    print("=" * 72)

    # Довідник препаратів
    amoxicillin = Medication("Амоксицилін", "Amoxicillinum", "капсули 500 мг")
    ceftriaxone = Medication("Цефтріаксон", "Ceftriaxonum", "флакон 1.0 г")
    ibuprofen = Medication("Ібупрофен", "Ibuprofenum", "таблетки 200 мг")

    # ------------------------------------------------------------------
    # ЮЗ-КЕЙС 1: Додати упаковку в аптечку
    # ------------------------------------------------------------------
    print("\n[ЮЗ-КЕЙС 1] Додавання упаковок препаратів в аптечку:")
    packages_to_add = [
        MedicationPackage("PKG-101", amoxicillin, date(2026, 11, 30), 20),  # прострочена
        MedicationPackage("PKG-102", amoxicillin, date(2027, 5, 15), 20),   # придатна (пізніша)
        MedicationPackage("PKG-103", amoxicillin, date(2027, 1, 20), 10),   # придатна (найближча)
        MedicationPackage("PKG-201", ceftriaxone, date(2026, 12, 1), 5),    # прострочена
        MedicationPackage("PKG-301", ibuprofen, date(2026, 12, 13), 30),    # граничний термін (сьогодні)
    ]

    for pkg in packages_to_add:
        kit.add_package(pkg)
        status = "ПРОСТРОЧЕНА" if pkg.is_expired(current_date) else "придатна"
        print(
            f"  + Додано {pkg.package_id}: {pkg.medication.name} ({pkg.medication.dosage_form}), "
            f"термін до {pkg.expiration_date.isoformat()}, к-сть: {pkg.quantity} од. [{status}]"
        )

    # ------------------------------------------------------------------
    # ЮЗ-КЕЙС 2: Видати препарат з упаковки з найближчим терміном придатності
    # ------------------------------------------------------------------
    print("\n[ЮЗ-КЕЙС 2] Видача препарату «Амоксицилін» (4 капсули) за правилом FEFO:")
    dispensed_pkg = kit.dispense("Амоксицилін", amount=4, current_date=current_date)
    print(
        f"  -> Видано з упаковки {dispensed_pkg.package_id} "
        f"(термін придатності до {dispensed_pkg.expiration_date.isoformat()}). "
        f"Залишок в упаковці: {dispensed_pkg.quantity} од."
    )

    # ------------------------------------------------------------------
    # ДЕМОНСТРАЦІЯ ПОРУШЕННЯ ПРАВИЛА: Прострочена упаковка не видається
    # ------------------------------------------------------------------
    print("\n[ПЕРЕВІРКА ПРАВИЛА] Спроба видати прострочений препарат «Цефтріаксон» (1 флакон):")
    try:
        kit.dispense("Цефтріаксон", amount=1, current_date=current_date)
    except ExpiredPackageError as exc:
        print(f"  [!] Видачу заблоковано ({type(exc).__name__}): {exc}")

    # ------------------------------------------------------------------
    # ЮЗ-КЕЙС 3: Показати прострочені упаковки
    # ------------------------------------------------------------------
    print("\n[ЮЗ-КЕЙС 3] Перелік прострочених упаковок в аптечці:")
    expired_list = kit.get_expired_packages(current_date)
    if not expired_list:
        print("  Прострочених упаковок не виявлено.")
    else:
        for pkg in expired_list:
            overdue_days = (current_date - pkg.expiration_date).days
            print(
                f"  - {pkg.package_id}: {pkg.medication.name} | "
                f"термін сплив {pkg.expiration_date.isoformat()} "
                f"(прострочено на {overdue_days} дн.) | залишок: {pkg.quantity} од."
            )

    print("\n" + "=" * 72)


if __name__ == "__main__":
    main()
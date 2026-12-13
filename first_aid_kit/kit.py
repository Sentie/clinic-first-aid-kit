"""Бізнес-логіка аптечки відділення (варіант 2)."""

from datetime import date

from .exceptions import (
    ExpiredPackageError,
    InsufficientStockError,
    MedicationNotFoundError,
)
from .models import MedicationPackage


class FirstAidKit:
    """Аптечка медичного відділення з контролем термінів придатності (FEFO)."""

    def __init__(self, department: str) -> None:
        if not department or not department.strip():
            raise ValueError("Назва відділення не може бути порожньою.")
        self.department: str = department.strip()
        self._packages: list[MedicationPackage] = []

    @property
    def packages(self) -> list[MedicationPackage]:
        """Повертає копію поточного списку упаковок в аптечці."""
        return list(self._packages)

    def add_package(self, package: MedicationPackage) -> None:
        """Юз-кейс 1: Додати упаковку препарату в аптечку."""
        if any(existing.package_id == package.package_id for existing in self._packages):
            raise ValueError(f"Упаковка з ID '{package.package_id}' вже зареєстрована в аптечці.")
        self._packages.append(package)

    def dispense(
        self,
        medication_name: str,
        amount: int,
        current_date: date,
    ) -> MedicationPackage:
        """Юз-кейс 2: Видати препарат з упаковки з найближчим терміном придатності.

        Бізнес-правило: прострочена упаковка не видається (current_date > expiration_date).
        """
        if not medication_name or not medication_name.strip():
            raise ValueError("Назва препарату для видачі не може бути порожньою.")
        if amount <= 0:
            raise ValueError("Кількість для видачі має бути додатною.")

        normalized_name = medication_name.strip().lower()
        matching = [
            pkg
            for pkg in self._packages
            if pkg.medication.name.strip().lower() == normalized_name and pkg.quantity > 0
        ]

        if not matching:
            raise MedicationNotFoundError(
                f"Препарат '{medication_name}' відсутній в аптечці відділення «{self.department}»."
            )

        valid_packages = [pkg for pkg in matching if not pkg.is_expired(current_date)]
        if not valid_packages:
            earliest_expired = min(matching, key=lambda p: p.expiration_date)
            raise ExpiredPackageError(
                f"Відмова у видачі препарату '{medication_name}': усі наявні упаковки "
                f"прострочені (наприклад, {earliest_expired.package_id}, термін до "
                f"{earliest_expired.expiration_date.isoformat()}, поточна дата {current_date.isoformat()})."
            )

        # FEFO (First-Expired, First-Out): сортування за найближчим терміном придатності
        valid_packages.sort(key=lambda p: (p.expiration_date, p.package_id))

        for candidate in valid_packages:
            if candidate.quantity >= amount:
                candidate.take(amount)
                if candidate.quantity == 0:
                    self._packages.remove(candidate)
                return candidate

        max_available = max(pkg.quantity for pkg in valid_packages)
        raise InsufficientStockError(
            f"Недостатній залишок препарату '{medication_name}' в одній придатній упаковці: "
            f"запитано {amount} од., максимально доступно в упаковці — {max_available} од."
        )

    def get_expired_packages(self, current_date: date) -> list[MedicationPackage]:
        """Юз-кейс 3: Показати всі прострочені упаковки в аптечці на задану дату."""
        expired = [pkg for pkg in self._packages if pkg.is_expired(current_date)]
        return sorted(expired, key=lambda p: (p.expiration_date, p.package_id))
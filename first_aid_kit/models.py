"""Моделі предметної області модуля «Аптечка відділення»."""

from dataclasses import dataclass
from datetime import date


@dataclass(frozen=True)
class Medication:
    """Лікарський препарат."""

    name: str
    active_substance: str
    dosage_form: str

    def __post_init__(self) -> None:
        if not self.name or not self.name.strip():
            raise ValueError("Назва препарату не може бути порожньою.")
        if not self.active_substance or not self.active_substance.strip():
            raise ValueError("Діюча речовина не може бути порожньою.")
        if not self.dosage_form or not self.dosage_form.strip():
            raise ValueError("Лікарська форма не може бути порожньою.")


@dataclass
class MedicationPackage:
    """Упаковка лікарського препарату з терміном придатності та залишком."""

    package_id: str
    medication: Medication
    expiration_date: date
    quantity: int

    def __post_init__(self) -> None:
        if not self.package_id or not self.package_id.strip():
            raise ValueError("Ідентифікатор упаковки не може бути порожнім.")
        if self.quantity <= 0:
            raise ValueError("Початкова кількість одиниць в упаковці має бути додатною.")

    def is_expired(self, current_date: date) -> bool:
        """Перевіряє, чи є упаковка простроченою на задану дату.

        Упаковка вважається придатною включно до дати expiration_date.
        Якщо current_date > expiration_date, упаковка є простроченою.
        """
        return current_date > self.expiration_date

    def take(self, amount: int) -> None:
        """Зменшує залишок одиниць препарату в упаковці."""
        if amount <= 0:
            raise ValueError("Кількість для списання має бути додатною.")
        if amount > self.quantity:
            raise ValueError(
                f"Неможливо списати {amount} од. з упаковки {self.package_id}: доступно {self.quantity} од."
            )
        self.quantity -= amount
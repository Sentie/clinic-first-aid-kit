"""Доменні винятки модуля «Аптечка відділення»."""


class FirstAidKitError(Exception):
    """Базовий виняток модуля аптечки відділення."""


class ExpiredPackageError(FirstAidKitError):
    """Порушення бізнес-правила: спроба видати прострочену упаковку препарату."""


class MedicationNotFoundError(FirstAidKitError):
    """Препарат із вказаною назвою відсутній в аптечці."""


class InsufficientStockError(FirstAidKitError):
    """Недостатня кількість одиниць препарату у придатних упаковках."""
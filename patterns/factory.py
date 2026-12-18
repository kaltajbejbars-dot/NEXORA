
from patterns.strategy import (
    KaspiQRStrategy,
    HalykQRStrategy,
    FreedomStrategy,
    BankCardStrategy
)


class PaymentFactory:

    _strategies = {
        "kaspi": KaspiQRStrategy,
        "halyk": HalykQRStrategy,
        "freedom": FreedomStrategy,
        "card": BankCardStrategy
    }

    @classmethod
    def create_payment(cls, method):
        method = (method or "").strip().lower()

        strategy_class = cls._strategies.get(method)

        if strategy_class is None:
            raise ValueError("Unsupported payment method.")

        return strategy_class()

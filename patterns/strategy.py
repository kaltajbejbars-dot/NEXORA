
from patterns.adapter import PaymentGatewayAdapter


class PaymentStrategy:
    method = None

    def __init__(self):
        self.gateway = PaymentGatewayAdapter()

    def pay(self, amount):
        raise NotImplementedError(
            "Subclasses must implement pay()."
        )

    def execute(self, amount):
        return self.gateway.process(
            amount,
            self.method
        )


class KaspiQRStrategy(PaymentStrategy):
    method = "kaspi"

    def pay(self, amount):
        return self.execute(amount)


class HalykQRStrategy(PaymentStrategy):
    method = "halyk"

    def pay(self, amount):
        return self.execute(amount)


class FreedomStrategy(PaymentStrategy):
    method = "freedom"

    def pay(self, amount):
        return self.execute(amount)


class BankCardStrategy(PaymentStrategy):
    method = "card"

    def pay(self, amount):
        return self.execute(amount)


class PriceComponent:

    def get_price(self):
        raise NotImplementedError


class BasePrice(PriceComponent):

    def __init__(self, amount):
        if amount < 0:
            raise ValueError("Price cannot be negative.")

        self.amount = amount

    def get_price(self):
        return self.amount


class PriceDecorator(PriceComponent):

    def __init__(self, component):
        self.component = component


class PercentageDiscount(PriceDecorator):

    def __init__(self, component, percentage):
        super().__init__(component)

        if not 0 <= percentage <= 100:
            raise ValueError(
                "Discount must be between 0 and 100."
            )

        self.percentage = percentage

    def get_price(self):
        original_price = self.component.get_price()

        discount = original_price * self.percentage / 100

        return round(original_price - discount)


class FixedDiscount(PriceDecorator):

    def __init__(self, component, discount):
        super().__init__(component)

        if discount < 0:
            raise ValueError(
                "Discount cannot be negative."
            )

        self.discount = discount

    def get_price(self):
        original_price = self.component.get_price()

        return max(0, original_price - self.discount)

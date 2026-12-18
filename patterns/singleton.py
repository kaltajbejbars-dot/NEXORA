
from config import Config


class StoreSettings:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(StoreSettings, cls).__new__(cls)

            cls._instance.store_name = Config.STORE_NAME
            cls._instance.currency = Config.CURRENCY
            cls._instance.country = "Kazakhstan"

            cls._instance.shipping_price = Config.SHIPPING_PRICE
            cls._instance.free_shipping_limit = (
                Config.FREE_SHIPPING_LIMIT
            )

        return cls._instance

    def format_price(self, amount):
        return f"{amount:,.0f} {self.currency}".replace(",", " ")

    def calculate_shipping(self, subtotal):
        if subtotal >= self.free_shipping_limit:
            return 0

        return self.shipping_price

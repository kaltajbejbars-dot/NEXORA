
# NEXORA Design Patterns Package

from patterns.singleton import StoreSettings
from patterns.adapter import DemoPaymentGateway, PaymentGatewayAdapter
from patterns.factory import PaymentFactory
from patterns.observer import (
    PaymentObserver,
    DatabaseNotificationObserver,
    NotificationManager
)
from patterns.decorator import (
    BasePrice,
    PercentageDiscount,
    FixedDiscount
)
from patterns.state import OrderStateManager

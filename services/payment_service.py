import uuid

from extensions import db
from models.payment import Payment
from patterns.factory import PaymentFactory
from patterns.state import OrderStateManager


class PaymentService:

    METHODS = {
        "kaspi",
        "halyk",
        "freedom",
        "card"
    }

    @staticmethod
    def process(order, method):
        method = (method or "").strip().lower()

        # Validate payment method
        if method not in PaymentService.METHODS:
            raise ValueError("Unsupported payment method.")

        # Prevent duplicate payments
        if order.payment is not None:
            raise ValueError("Payment has already been created.")

        # Create payment strategy
        strategy = PaymentFactory.create_payment(method)

        # Process simulated transaction
        result = strategy.pay(order.total_amount)

        if not isinstance(result, dict):
            raise ValueError("Invalid payment gateway response.")

        success = bool(result.get("success", False))

        reference = (
            result.get("reference")
            or str(uuid.uuid4())
        )

        # Create payment record
        payment = Payment(
            order_id=order.id,
            amount=order.total_amount,
            method=method,
            status="success" if success else "failed",
            transaction_reference=reference
        )

        db.session.add(payment)

        # Change order status using State Pattern
        if success:
            OrderStateManager.transition(
                order,
                "paid"
            )

        db.session.flush()

        return payment, result
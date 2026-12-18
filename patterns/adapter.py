
import uuid


class DemoPaymentGateway:
    """
    Simulated payment gateway.
    It does not connect to real banking systems.
    """

    def make_transaction(self, amount, method):
        if amount <= 0:
            return {
                "approved": False,
                "transaction_id": None,
                "message": "Invalid payment amount."
            }

        return {
            "approved": True,
            "transaction_id": str(uuid.uuid4()),
            "message": f"Demo payment through {method} approved."
        }


class PaymentGatewayAdapter:
    def __init__(self, gateway=None):
        self.gateway = gateway or DemoPaymentGateway()

    def process(self, amount, method):
        response = self.gateway.make_transaction(
            amount,
            method
        )

        return {
            "success": bool(response.get("approved")),
            "reference": response.get("transaction_id"),
            "message": response.get("message", "Payment failed.")
        }

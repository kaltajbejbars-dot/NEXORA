
from extensions import db

from models.cart import CartItem
from models.order import Order, OrderItem

from patterns.singleton import StoreSettings
from patterns.decorator import BasePrice, PercentageDiscount
from patterns.observer import (
    NotificationManager,
    DatabaseNotificationObserver
)
from patterns.state import OrderStateManager

from services.payment_service import PaymentService


class OrderService:

    @staticmethod
    def checkout(user_id, shipping_address, payment_method):
        shipping_address = (shipping_address or "").strip()

        if len(shipping_address) < 8:
            raise ValueError(
                "Please enter a valid shipping address."
            )

        cart_items = CartItem.query.filter_by(
            user_id=user_id
        ).all()

        if not cart_items:
            raise ValueError("Your cart is empty.")

        try:
            subtotal = 0

            for item in cart_items:
                product = item.product

                if not product or not product.is_active:
                    raise ValueError(
                        "One of the products is unavailable."
                    )

                if item.quantity > product.stock:
                    raise ValueError(
                        f"Not enough stock for {product.name}."
                    )

                subtotal += product.price * item.quantity

            # Decorator Pattern: WELCOME10 discount.
            original_price = BasePrice(subtotal)
            discounted_price = PercentageDiscount(
                original_price,
                10
            )

            final_subtotal = discounted_price.get_price()

            discount_amount = subtotal - final_subtotal

            # Singleton Pattern: store settings.
            settings = StoreSettings()

            shipping_amount = settings.calculate_shipping(
                final_subtotal
            )

            total_amount = final_subtotal + shipping_amount

            order = Order(
                user_id=user_id,
                total_amount=total_amount,
                shipping_amount=shipping_amount,
                discount_amount=discount_amount,
                status="pending",
                shipping_address=shipping_address
            )

            db.session.add(order)
            db.session.flush()

            # Save product information as order snapshots.
            for item in cart_items:
                order_item = OrderItem(
                    order_id=order.id,
                    product_id=item.product_id,
                    product_name=item.product.name,
                    unit_price=item.product.price,
                    quantity=item.quantity
                )

                db.session.add(order_item)

            db.session.flush()

            # Factory + Strategy + Adapter + State.
            payment, payment_result = PaymentService.process(
                order,
                payment_method
            )

            # Reduce product stock after successful payment.
            for item in cart_items:
                item.product.stock -= item.quantity

            # Remove purchased items from the user's cart.
            for item in cart_items:
                db.session.delete(item)

            # Observer Pattern: create notification.
            notification_manager = NotificationManager()

            notification_manager.attach(
                DatabaseNotificationObserver()
            )

            notification_manager.notify(
                user_id,
                f"Your order #{order.id} has been paid successfully.",
                order.id
            )

            db.session.commit()

            return order

        except Exception:
            db.session.rollback()
            raise

    @staticmethod
    def change_status(order_id, new_status):
        try:
            order = db.session.get(Order, order_id)

            if not order:
                raise ValueError("Order not found.")

            OrderStateManager.transition(
                order,
                new_status
            )

            notification_manager = NotificationManager()

            notification_manager.attach(
                DatabaseNotificationObserver()
            )

            notification_manager.notify(
                order.user_id,
                f"Your order #{order.id} status changed to {new_status}.",
                order.id
            )

            db.session.commit()

            return order

        except Exception:
            db.session.rollback()
            raise

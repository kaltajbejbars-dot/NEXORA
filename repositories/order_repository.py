
from extensions import db
from models.order import Order


class OrderRepository:

    @staticmethod
    def get_by_id(order_id):
        return db.session.get(Order, order_id)

    @staticmethod
    def get_for_user(order_id, user_id):
        return Order.query.filter_by(
            id=order_id,
            user_id=user_id
        ).first()

    @staticmethod
    def get_user_orders(user_id):
        return Order.query.filter_by(
            user_id=user_id
        ).order_by(
            Order.created_at.desc()
        ).all()

    @staticmethod
    def get_all():
        return Order.query.order_by(
            Order.created_at.desc()
        ).all()

    @staticmethod
    def save(order):
        db.session.add(order)
        db.session.commit()
        return order

    @staticmethod
    def count():
        return Order.query.count()

    @staticmethod
    def get_total_revenue():
        from models.payment import Payment

        result = db.session.query(
            db.func.coalesce(
                db.func.sum(Payment.amount),
                0
            )
        ).filter(
            Payment.status == "success"
        ).scalar()

        return int(result or 0)

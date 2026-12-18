
from extensions import db
from models.user import User


class UserRepository:

    @staticmethod
    def get_by_id(user_id):
        return db.session.get(User, user_id)

    @staticmethod
    def get_by_email(email):
        if not email:
            return None

        return User.query.filter_by(
            email=email.strip().lower()
        ).first()

    @staticmethod
    def create(user):
        db.session.add(user)
        db.session.commit()
        return user

    @staticmethod
    def get_all():
        return User.query.order_by(
            User.created_at.desc()
        ).all()

    @staticmethod
    def count():
        return User.query.count()

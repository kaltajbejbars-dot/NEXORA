
from extensions import db
from models.order import Notification


class PaymentObserver:

    def update(self, user_id, message, order_id=None):
        raise NotImplementedError(
            "Subclasses must implement update()."
        )


class DatabaseNotificationObserver(PaymentObserver):

    def update(self, user_id, message, order_id=None):
        notification = Notification(
            user_id=user_id,
            order_id=order_id,
            message=message
        )

        db.session.add(notification)

        # Commit is handled by the calling service.


class NotificationManager:

    def __init__(self):
        self._observers = []

    def attach(self, observer):
        if observer not in self._observers:
            self._observers.append(observer)

    def detach(self, observer):
        if observer in self._observers:
            self._observers.remove(observer)

    def notify(self, user_id, message, order_id=None):
        for observer in self._observers:
            observer.update(
                user_id,
                message,
                order_id
            )

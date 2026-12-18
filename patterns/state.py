
class OrderState:

    name = None
    allowed_transitions = set()

    def can_transition_to(self, new_status):
        return new_status in self.allowed_transitions


class PendingState(OrderState):
    name = "pending"
    allowed_transitions = {"paid", "cancelled"}


class PaidState(OrderState):
    name = "paid"
    allowed_transitions = {"processing", "cancelled"}


class ProcessingState(OrderState):
    name = "processing"
    allowed_transitions = {"shipped", "cancelled"}


class ShippedState(OrderState):
    name = "shipped"
    allowed_transitions = {"delivered"}


class DeliveredState(OrderState):
    name = "delivered"
    allowed_transitions = set()


class CancelledState(OrderState):
    name = "cancelled"
    allowed_transitions = set()


class OrderStateManager:

    _states = {
        "pending": PendingState,
        "paid": PaidState,
        "processing": ProcessingState,
        "shipped": ShippedState,
        "delivered": DeliveredState,
        "cancelled": CancelledState
    }

    @classmethod
    def get_state(cls, status):
        state_class = cls._states.get(status)

        if state_class is None:
            raise ValueError("Unknown order status.")

        return state_class()

    @classmethod
    def transition(cls, order, new_status):
        current_state = cls.get_state(order.status)

        if new_status not in cls._states:
            raise ValueError("Unknown new order status.")

        if not current_state.can_transition_to(new_status):
            raise ValueError(
                f"Cannot change order status "
                f"from {order.status} to {new_status}."
            )

        order.status = new_status

        return order

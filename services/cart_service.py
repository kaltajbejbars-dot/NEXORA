
from extensions import db

from models.cart import CartItem
from models.product import Product


class CartService:

    @staticmethod
    def get_items(user_id):
        return CartItem.query.filter_by(
            user_id=user_id
        ).all()

    @staticmethod
    def add_item(user_id, product_id, quantity=1):
        if quantity < 1:
            raise ValueError("Quantity must be at least 1.")

        product = db.session.get(Product, product_id)

        if not product or not product.is_active:
            raise ValueError("Product is unavailable.")

        if product.stock < quantity:
            raise ValueError("Not enough products in stock.")

        item = CartItem.query.filter_by(
            user_id=user_id,
            product_id=product_id
        ).first()

        if item:
            new_quantity = item.quantity + quantity

            if new_quantity > product.stock:
                raise ValueError("Not enough products in stock.")

            item.quantity = new_quantity
        else:
            item = CartItem(
                user_id=user_id,
                product_id=product_id,
                quantity=quantity
            )

            db.session.add(item)

        db.session.commit()

        return item

    @staticmethod
    def update_quantity(user_id, item_id, quantity):
        item = CartItem.query.filter_by(
            id=item_id,
            user_id=user_id
        ).first()

        if not item:
            raise ValueError("Cart item not found.")

        if quantity < 1:
            raise ValueError("Quantity must be at least 1.")

        if quantity > item.product.stock:
            raise ValueError("Not enough products in stock.")

        item.quantity = quantity

        db.session.commit()

        return item

    @staticmethod
    def remove_item(user_id, item_id):
        item = CartItem.query.filter_by(
            id=item_id,
            user_id=user_id
        ).first()

        if not item:
            raise ValueError("Cart item not found.")

        db.session.delete(item)
        db.session.commit()

        return True

    @staticmethod
    def clear(user_id):
        CartItem.query.filter_by(
            user_id=user_id
        ).delete()

        db.session.commit()

    @staticmethod
    def subtotal(user_id):
        items = CartService.get_items(user_id)

        return sum(
            item.product.price * item.quantity
            for item in items
        )

    @staticmethod
    def count(user_id):
        items = CartService.get_items(user_id)

        return sum(item.quantity for item in items)

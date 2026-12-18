
from datetime import datetime, timezone

from extensions import db


class Product(db.Model):
    __tablename__ = "products"

    id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=False,
        default=""
    )

    price = db.Column(
        db.Integer,
        nullable=False
    )

    stock = db.Column(
        db.Integer,
        nullable=False,
        default=0
    )

    image_url = db.Column(
        db.String(500)
    )

    is_active = db.Column(
        db.Boolean,
        default=True,
        nullable=False
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("categories.id", ondelete="RESTRICT"),
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=lambda: datetime.now(timezone.utc),
        nullable=False
    )

    category = db.relationship(
        "Category",
        back_populates="products"
    )

    cart_items = db.relationship(
        "CartItem",
        back_populates="product"
    )

    __table_args__ = (
        db.CheckConstraint(
            "price >= 0",
            name="check_product_price"
        ),
        db.CheckConstraint(
            "stock >= 0",
            name="check_product_stock"
        ),
    )

    def __repr__(self):
        return f"<Product {self.name}>"

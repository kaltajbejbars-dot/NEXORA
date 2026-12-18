
import unittest

from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker
from sqlalchemy.pool import StaticPool

from app import create_app
from extensions import db
from models import User, Category, Product
from services.cart_service import CartService
from services.payment_service import PaymentService


class NEXORATestCase(unittest.TestCase):

    def setUp(self):
        self.app = create_app()

        self.app.config.update(
            TESTING=True,
            WTF_CSRF_ENABLED=False,
            SECRET_KEY="test-secret-key"
        )

        self.context = self.app.app_context()
        self.context.push()

        # Create a separate in-memory database for each test.
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool
        )

        self.connection = self.engine.connect()
        self.transaction = self.connection.begin()

        self.session_factory = sessionmaker(
            bind=self.connection
        )
        self.session = scoped_session(self.session_factory)

        db.session = self.session

        db.metadata.create_all(bind=self.connection)

        self.user = User(
            username="testuser",
            email="test@example.com"
        )
        self.user.set_password("TestPassword123")

        self.category = Category(
            name="Electronics",
            description="Electronic products"
        )

        db.session.add_all([self.user, self.category])
        db.session.flush()

        self.product = Product(
            name="Test Laptop",
            description="Test product",
            price=100000,
            stock=10,
            category_id=self.category.id,
            is_active=True
        )

        db.session.add(self.product)
        db.session.commit()

    def tearDown(self):
        db.session.remove()
        self.transaction.rollback()
        self.connection.close()
        self.engine.dispose()
        self.context.pop()

    def test_password_hashing(self):
        self.assertTrue(
            self.user.check_password("TestPassword123")
        )
        self.assertFalse(
            self.user.check_password("WrongPassword")
        )

    def test_add_product_to_cart(self):
        item = CartService.add_item(
            self.user.id,
            self.product.id,
            2
        )

        self.assertEqual(item.quantity, 2)
        self.assertEqual(item.product_id, self.product.id)

    def test_cart_subtotal_and_count(self):
        CartService.add_item(
            self.user.id,
            self.product.id,
            3
        )

        self.assertEqual(
            CartService.subtotal(self.user.id),
            300000
        )
        self.assertEqual(
            CartService.count(self.user.id),
            3
        )

    def test_invalid_cart_quantity(self):
        with self.assertRaises(ValueError):
            CartService.add_item(
                self.user.id,
                self.product.id,
                0
            )

    def test_insufficient_stock(self):
        with self.assertRaises(ValueError):
            CartService.add_item(
                self.user.id,
                self.product.id,
                100
            )

    def test_invalid_payment_method(self):
        with self.assertRaises(ValueError):
            PaymentService.process(
                None,
                "invalid_method"
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)

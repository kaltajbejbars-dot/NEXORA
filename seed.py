
import os

from app import app
from extensions import db

from models.user import User
from models.category import Category
from models.product import Product


CATEGORIES = [
    {
        "name": "Electronics",
        "description": "Technology, gadgets and electronic devices."
    },
    {
        "name": "Fashion",
        "description": "Modern clothing and fashion essentials."
    },
    {
        "name": "Accessories",
        "description": "Premium accessories for everyday life."
    },
    {
        "name": "Home & Living",
        "description": "Products for a comfortable modern home."
    }
]


PRODUCTS = [
    {
        "name": "NEXORA Studio Headphones",
        "description": "Premium wireless headphones with immersive sound and a comfortable design.",
        "price": 45990,
        "stock": 25,
        "category": "Electronics",
        "image_url": "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=900"
    },
    {
        "name": "Ultra Smart Watch",
        "description": "Modern smartwatch with activity tracking and a bright display.",
        "price": 62990,
        "stock": 18,
        "category": "Electronics",
        "image_url": "https://images.unsplash.com/photo-1523275335684-37898b6baf30?w=900"
    },
    {
        "name": "Wireless Earbuds Pro",
        "description": "Compact wireless earbuds with clear audio and a charging case.",
        "price": 29990,
        "stock": 30,
        "category": "Electronics",
        "image_url": "https://images.unsplash.com/photo-1606220945770-b5b6c2c55bf1?w=900"
    },
    {
        "name": "Minimalist Backpack",
        "description": "Everyday backpack with a clean design and practical storage.",
        "price": 24990,
        "stock": 20,
        "category": "Fashion",
        "image_url": "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=900"
    },
    {
        "name": "Classic Sneakers",
        "description": "Versatile sneakers designed for everyday comfort.",
        "price": 38990,
        "stock": 15,
        "category": "Fashion",
        "image_url": "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=900"
    },
    {
        "name": "Premium Sunglasses",
        "description": "Modern sunglasses with a timeless frame.",
        "price": 19990,
        "stock": 22,
        "category": "Accessories",
        "image_url": "https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=900"
    },
    {
        "name": "Leather Wallet",
        "description": "Compact wallet with a minimalist leather finish.",
        "price": 14990,
        "stock": 35,
        "category": "Accessories",
        "image_url": "https://images.unsplash.com/photo-1627123424574-724758594e93?w=900"
    },
    {
        "name": "Modern Desk Lamp",
        "description": "Elegant desk lamp for a modern workspace.",
        "price": 17990,
        "stock": 12,
        "category": "Home & Living",
        "image_url": "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=900"
    },
    {
        "name": "Minimal Ceramic Vase",
        "description": "Decorative ceramic vase for a stylish interior.",
        "price": 11990,
        "stock": 16,
        "category": "Home & Living",
        "image_url": "https://images.unsplash.com/photo-1578500494198-246f612d3b3d?w=900"
    },
    {
        "name": "Portable Bluetooth Speaker",
        "description": "Portable speaker with wireless connectivity and rich sound.",
        "price": 34990,
        "stock": 19,
        "category": "Electronics",
        "image_url": "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=900"
    },
    {
        "name": "Premium Wristwatch",
        "description": "Elegant wristwatch suitable for everyday and formal outfits.",
        "price": 54990,
        "stock": 10,
        "category": "Accessories",
        "image_url": "https://images.unsplash.com/photo-1524805444758-089113d48a6d?w=900"
    },
    {
        "name": "Modern Lounge Chair",
        "description": "Comfortable contemporary chair for a stylish living space.",
        "price": 89990,
        "stock": 6,
        "category": "Home & Living",
        "image_url": "https://images.unsplash.com/photo-1503602642458-232111445657?w=900"
    }
]


def seed_database():
    with app.app_context():
        db.create_all()

        category_map = {}

        # Create categories.
        for category_data in CATEGORIES:
            category = Category.query.filter_by(
                name=category_data["name"]
            ).first()

            if not category:
                category = Category(
                    name=category_data["name"],
                    description=category_data["description"]
                )

                db.session.add(category)

            category_map[category_data["name"]] = category

        db.session.flush()

        # Create initial products without duplicates.
        for product_data in PRODUCTS:
            existing_product = Product.query.filter_by(
                name=product_data["name"]
            ).first()

            if existing_product:
                continue

            product = Product(
                name=product_data["name"],
                description=product_data["description"],
                price=product_data["price"],
                stock=product_data["stock"],
                category_id=category_map[
                    product_data["category"]
                ].id,
                image_url=product_data["image_url"],
                is_active=True
            )

            db.session.add(product)

        # Create or update the administrator account.
        admin_email = os.environ.get(
            "NEXORA_ADMIN_EMAIL",
            "admin@nexora.kz"
        ).strip().lower()

        admin_password = os.environ.get(
            "NEXORA_ADMIN_PASSWORD",
            ""
        )

        if len(admin_password) < 12:
            raise ValueError(
                "Set NEXORA_ADMIN_PASSWORD to a password "
                "with at least 12 characters."
            )

        admin_user = User.query.filter_by(
            email=admin_email
        ).first()

        if not admin_user:
            admin_user = User(
                username="NEXORA Administrator",
                email=admin_email,
                role="admin"
            )

            db.session.add(admin_user)

        admin_user.role = "admin"
        admin_user.set_password(admin_password)

        db.session.commit()

        print("===================================")
        print("       NEXORA DATABASE READY       ")
        print("===================================")
        print(f"Admin email: {admin_email}")
        print("Admin password: configured securely")
        print(f"Categories: {Category.query.count()}")
        print(f"Products: {Product.query.count()}")
        print("Database initialization completed.")
        print("===================================")


if __name__ == "__main__":
    seed_database()

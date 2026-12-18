
from extensions import db
from models.product import Product


class ProductRepository:

    @staticmethod
    def get_all(search=None, category_id=None):
        query = Product.query.filter_by(is_active=True)

        if search:
            search = search.strip()

            query = query.filter(
                Product.name.ilike(f"%{search}%")
            )

        if category_id:
            query = query.filter_by(
                category_id=category_id
            )

        return query.order_by(
            Product.created_at.desc()
        ).all()

    @staticmethod
    def get_by_id(product_id):
        return db.session.get(Product, product_id)

    @staticmethod
    def get_featured(limit=8):
        return Product.query.filter_by(
            is_active=True
        ).order_by(
            Product.created_at.desc()
        ).limit(limit).all()

    @staticmethod
    def get_by_category(category_id):
        return Product.query.filter_by(
            category_id=category_id,
            is_active=True
        ).all()

    @staticmethod
    def create(product):
        db.session.add(product)
        db.session.commit()
        return product

    @staticmethod
    def save(product):
        db.session.add(product)
        db.session.commit()
        return product

    @staticmethod
    def delete(product):
        product.is_active = False
        db.session.commit()
        return True

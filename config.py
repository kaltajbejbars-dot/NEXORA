import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "nexora-development-key-change-this")
    SQLALCHEMY_DATABASE_URI = "sqlite:///nexora.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    STORE_NAME = "NEXORA"
    CURRENCY = "₸"
    SHIPPING_PRICE = 1500
    FREE_SHIPPING_LIMIT = 50000

    MAX_CONTENT_LENGTH = 5 * 1024 * 1024
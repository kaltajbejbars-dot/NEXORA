
from models.user import User
from repositories.user_repository import UserRepository


class AuthService:

    @staticmethod
    def register(username, email, password, phone=None):
        username = (username or "").strip()
        email = (email or "").strip().lower()
        password = password or ""

        if len(username) < 2:
            raise ValueError(
                "Username must contain at least 2 characters."
            )

        if len(email) < 5 or "@" not in email:
            raise ValueError("Enter a valid email address.")

        if len(password) < 8:
            raise ValueError(
                "Password must contain at least 8 characters."
            )

        if UserRepository.get_by_email(email):
            raise ValueError(
                "An account with this email already exists."
            )

        user = User(
            username=username,
            email=email,
            phone=(phone or "").strip() or None,
            role="user"
        )

        user.set_password(password)

        return UserRepository.create(user)

    @staticmethod
    def authenticate(email, password):
        user = UserRepository.get_by_email(email)

        if user and user.check_password(password or ""):
            return user

        return None


import os
import uuid
from pathlib import Path
from functools import wraps
from urllib.parse import urlsplit

from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    abort
)

from flask_login import (
    current_user,
    login_user,
    logout_user,
    login_required
)

from werkzeug.utils import secure_filename

from extensions import db, login_manager, csrf

from models import (
    User,
    Category,
    Product,
    Order,
    Notification
)

from repositories.product_repository import ProductRepository
from repositories.user_repository import UserRepository
from repositories.order_repository import OrderRepository

from services.auth_service import AuthService
from services.cart_service import CartService
from services.order_service import OrderService

from patterns.singleton import StoreSettings


ALLOWED_IMAGE_EXTENSIONS = {
    "png",
    "jpg",
    "jpeg",
    "webp"
}


def create_app():
    app = Flask(__name__)

    app.config.from_object("config.Config")

    app.config["UPLOAD_FOLDER"] = (
        Path(app.static_folder) / "images"
    )

    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    app.config["UPLOAD_FOLDER"].mkdir(
        parents=True,
        exist_ok=True
    )

    @login_manager.user_loader
    def load_user(user_id):
        try:
            return db.session.get(User, int(user_id))
        except (TypeError, ValueError):
            return None

    def admin_required(view):
        @wraps(view)
        @login_required
        def wrapped_view(*args, **kwargs):
            if not current_user.is_admin:
                abort(403)

            return view(*args, **kwargs)

        return wrapped_view

    def save_product_image(file):
        if not file or not file.filename:
            return None

        original_name = secure_filename(file.filename)

        if "." not in original_name:
            raise ValueError("Invalid image filename.")

        extension = original_name.rsplit(".", 1)[1].lower()

        if extension not in ALLOWED_IMAGE_EXTENSIONS:
            raise ValueError(
                "Allowed image formats: PNG, JPG, JPEG, WEBP."
            )

        filename = f"{uuid.uuid4().hex}.{extension}"

        upload_folder = Path(app.config["UPLOAD_FOLDER"])
        upload_folder.mkdir(parents=True, exist_ok=True)

        file.save(upload_folder / filename)

        return url_for(
            "static",
            filename=f"images/{filename}"
        )

    def safe_redirect_target(target):
        if not target:
            return None

        parsed = urlsplit(target)

        if parsed.scheme or parsed.netloc:
            return None

        if not target.startswith("/") or target.startswith("//"):
            return None

        return target

    @app.context_processor
    def inject_global_data():
        cart_count = 0
        notification_count = 0

        if current_user.is_authenticated:
            cart_count = CartService.count(current_user.id)

            notification_count = Notification.query.filter_by(
                user_id=current_user.id,
                is_read=False
            ).count()

        return {
            "store": StoreSettings(),
            "cart_count": cart_count,
            "notification_count": notification_count
        }

    # --------------------------------------------------
    # HOME
    # --------------------------------------------------

    @app.route("/")
    def index():
        featured_products = ProductRepository.get_featured(8)

        categories = Category.query.order_by(
            Category.name
        ).all()

        return render_template(
            "index.html",
            products=featured_products,
            categories=categories
        )

    # --------------------------------------------------
    # PRODUCT CATALOG
    # --------------------------------------------------

    @app.route("/products")
    def products():
        search = request.args.get("search", "").strip()
        category_id = request.args.get("category", type=int)

        all_products = ProductRepository.get_all(
            search=search,
            category_id=category_id
        )

        categories = Category.query.order_by(
            Category.name
        ).all()

        return render_template(
            "products.html",
            products=all_products,
            categories=categories,
            search=search,
            selected_category=category_id
        )

    @app.route("/product/<int:product_id>")
    def product_details(product_id):
        product = ProductRepository.get_by_id(product_id)

        if not product or not product.is_active:
            abort(404)

        return render_template(
            "product_details.html",
            product=product
        )

    # --------------------------------------------------
    # AUTHENTICATION
    # --------------------------------------------------

    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("index"))

        if request.method == "POST":
            try:
                user = AuthService.register(
                    username=request.form.get("username"),
                    email=request.form.get("email"),
                    password=request.form.get("password"),
                    phone=request.form.get("phone")
                )

                login_user(user)

                flash(
                    "Your NEXORA account has been created.",
                    "success"
                )

                return redirect(url_for("dashboard"))

            except ValueError as error:
                db.session.rollback()
                flash(str(error), "danger")

        return render_template("register.html")

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("index"))

        if request.method == "POST":
            email = request.form.get("email", "")
            password = request.form.get("password", "")

            user = AuthService.authenticate(
                email,
                password
            )

            if user:
                login_user(user)

                flash(
                    f"Welcome back, {user.username}!",
                    "success"
                )

                target = safe_redirect_target(
                    request.args.get("next")
                )

                if target:
                    return redirect(target)

                if user.is_admin:
                    return redirect(url_for("admin"))

                return redirect(url_for("dashboard"))

            flash(
                "Incorrect email or password.",
                "danger"
            )

        return render_template("login.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()

        flash(
            "You have been logged out.",
            "info"
        )

        return redirect(url_for("index"))

    # --------------------------------------------------
    # SHOPPING CART
    # --------------------------------------------------

    @app.route("/cart")
    @login_required
    def cart():
        items = CartService.get_items(current_user.id)
        subtotal = CartService.subtotal(current_user.id)

        settings = StoreSettings()
        shipping = settings.calculate_shipping(subtotal)

        total = subtotal + shipping

        return render_template(
            "cart.html",
            items=items,
            subtotal=subtotal,
            shipping=shipping,
            total=total
        )

    @app.route("/cart/add/<int:product_id>", methods=["POST"])
    @login_required
    def cart_add(product_id):
        try:
            quantity = request.form.get(
                "quantity",
                default=1,
                type=int
            )

            CartService.add_item(
                current_user.id,
                product_id,
                quantity
            )

            flash(
                "Product added to your cart.",
                "success"
            )

        except ValueError as error:
            db.session.rollback()
            flash(str(error), "danger")

        return redirect(
            request.referrer or url_for("products")
        )

    @app.route("/cart/update/<int:item_id>", methods=["POST"])
    @login_required
    def cart_update(item_id):
        try:
            quantity = request.form.get(
                "quantity",
                type=int
            )

            if quantity is None:
                raise ValueError("Invalid quantity.")

            CartService.update_quantity(
                current_user.id,
                item_id,
                quantity
            )

            flash(
                "Cart updated.",
                "success"
            )

        except ValueError as error:
            db.session.rollback()
            flash(str(error), "danger")

        return redirect(url_for("cart"))

    @app.route("/cart/remove/<int:item_id>", methods=["POST"])
    @login_required
    def cart_remove(item_id):
        try:
            CartService.remove_item(
                current_user.id,
                item_id
            )

            flash(
                "Product removed from cart.",
                "info"
            )

        except ValueError as error:
            flash(str(error), "danger")

        return redirect(url_for("cart"))

    # --------------------------------------------------
    # CHECKOUT
    # --------------------------------------------------

    @app.route("/checkout", methods=["GET", "POST"])
    @login_required
    def checkout():
        items = CartService.get_items(current_user.id)

        if not items:
            flash(
                "Your cart is empty.",
                "warning"
            )

            return redirect(url_for("cart"))

        subtotal = CartService.subtotal(current_user.id)

        # The current order service applies a 10% discount.
        discount = round(subtotal * 0.10)
        discounted_subtotal = subtotal - discount

        settings = StoreSettings()
        shipping = settings.calculate_shipping(
            discounted_subtotal
        )

        total = discounted_subtotal + shipping

        if request.method == "POST":
            try:
                order = OrderService.checkout(
                    user_id=current_user.id,
                    shipping_address=request.form.get(
                        "shipping_address"
                    ),
                    payment_method=request.form.get(
                        "payment_method"
                    )
                )

                flash(
                    f"Order #{order.id} created successfully!",
                    "success"
                )

                return redirect(url_for("orders"))

            except ValueError as error:
                db.session.rollback()
                flash(str(error), "danger")

            except Exception:
                db.session.rollback()
                app.logger.exception("Checkout failed.")
                flash(
                    "Checkout could not be completed. Please try again.",
                    "danger"
                )

        return render_template(
            "checkout.html",
            items=items,
            subtotal=subtotal,
            discount=discount,
            shipping=shipping,
            total=total
        )

    # --------------------------------------------------
    # USER DASHBOARD
    # --------------------------------------------------

    @app.route("/dashboard")
    @login_required
    def dashboard():
        user_orders = OrderRepository.get_user_orders(
            current_user.id
        )

        notifications = Notification.query.filter_by(
            user_id=current_user.id
        ).order_by(
            Notification.created_at.desc()
        ).limit(10).all()

        return render_template(
            "dashboard.html",
            user=current_user,
            orders=user_orders[:5],
            notifications=notifications
        )

    @app.route("/orders")
    @login_required
    def orders():
        user_orders = OrderRepository.get_user_orders(
            current_user.id
        )

        return render_template(
            "orders.html",
            orders=user_orders
        )

    @app.route(
        "/notifications/read/<int:notification_id>",
        methods=["POST"]
    )
    @login_required
    def notification_read(notification_id):
        notification = Notification.query.filter_by(
            id=notification_id,
            user_id=current_user.id
        ).first_or_404()

        notification.is_read = True

        db.session.commit()

        flash(
            "Notification marked as read.",
            "success"
        )

        return redirect(
            request.referrer or url_for("dashboard")
        )

    # --------------------------------------------------
    # ADMIN DASHBOARD
    # --------------------------------------------------

    @app.route("/admin")
    @admin_required
    def admin():
        total_users = UserRepository.count()

        total_products = Product.query.filter_by(
            is_active=True
        ).count()

        total_orders = OrderRepository.count()

        revenue = OrderRepository.get_total_revenue()

        recent_orders = OrderRepository.get_all()[:10]

        all_products = Product.query.order_by(
            Product.created_at.desc()
        ).all()

        categories = Category.query.order_by(
            Category.name
        ).all()

        users = UserRepository.get_all()[:20]

        return render_template(
            "admin.html",
            total_users=total_users,
            total_products=total_products,
            total_orders=total_orders,
            revenue=revenue,
            recent_orders=recent_orders,
            products=all_products,
            categories=categories,
            users=users
        )

    # --------------------------------------------------
    # ADMIN: ADD PRODUCT
    # --------------------------------------------------

    @app.route(
        "/admin/product/add",
        methods=["POST"]
    )
    @admin_required
    def admin_add_product():
        try:
            name = request.form.get(
                "name",
                ""
            ).strip()

            description = request.form.get(
                "description",
                ""
            ).strip()

            price = request.form.get(
                "price",
                type=int
            )

            stock = request.form.get(
                "stock",
                type=int
            )

            category_id = request.form.get(
                "category_id",
                type=int
            )

            if len(name) < 2:
                raise ValueError(
                    "Product name must contain at least 2 characters."
                )

            if price is None or price < 0:
                raise ValueError("Invalid product price.")

            if stock is None or stock < 0:
                raise ValueError("Invalid stock quantity.")

            category = db.session.get(
                Category,
                category_id
            )

            if not category:
                raise ValueError("Select a valid category.")

            image_url = request.form.get(
                "image_url",
                ""
            ).strip()

            uploaded_image = request.files.get("image")

            if uploaded_image and uploaded_image.filename:
                image_url = save_product_image(uploaded_image)

            product = Product(
                name=name,
                description=description,
                price=price,
                stock=stock,
                category_id=category_id,
                image_url=image_url or None,
                is_active=True
            )

            db.session.add(product)
            db.session.commit()

            flash(
                "New product added successfully.",
                "success"
            )

        except ValueError as error:
            db.session.rollback()
            flash(str(error), "danger")

        except Exception:
            db.session.rollback()
            app.logger.exception("Product creation failed.")

            flash(
                "Could not add product.",
                "danger"
            )

        return redirect(url_for("admin"))

    # --------------------------------------------------
    # ADMIN: EDIT PRODUCT
    # --------------------------------------------------

    @app.route(
        "/admin/product/edit/<int:product_id>",
        methods=["POST"]
    )
    @admin_required
    def admin_edit_product(product_id):
        product = db.session.get(
            Product,
            product_id
        )

        if not product:
            abort(404)

        try:
            name = request.form.get(
                "name",
                ""
            ).strip()

            description = request.form.get(
                "description",
                ""
            ).strip()

            price = request.form.get(
                "price",
                type=int
            )

            stock = request.form.get(
                "stock",
                type=int
            )

            category_id = request.form.get(
                "category_id",
                type=int
            )

            if len(name) < 2:
                raise ValueError("Invalid product name.")

            if price is None or price < 0:
                raise ValueError("Invalid product price.")

            if stock is None or stock < 0:
                raise ValueError("Invalid stock quantity.")

            category = db.session.get(
                Category,
                category_id
            )

            if not category:
                raise ValueError("Invalid category.")

            product.name = name
            product.description = description
            product.price = price
            product.stock = stock
            product.category_id = category_id

            uploaded_image = request.files.get("image")

            if uploaded_image and uploaded_image.filename:
                product.image_url = save_product_image(
                    uploaded_image
                )
            else:
                external_image = request.form.get(
                    "image_url",
                    ""
                ).strip()

                if external_image:
                    product.image_url = external_image

            db.session.commit()

            flash(
                "Product updated successfully.",
                "success"
            )

        except ValueError as error:
            db.session.rollback()
            flash(str(error), "danger")

        except Exception:
            db.session.rollback()
            app.logger.exception("Product update failed.")

            flash(
                "Could not update product.",
                "danger"
            )

        return redirect(url_for("admin"))

    # --------------------------------------------------
    # ADMIN: DELETE PRODUCT
    # --------------------------------------------------

    @app.route(
        "/admin/product/delete/<int:product_id>",
        methods=["POST"]
    )
    @admin_required
    def admin_delete_product(product_id):
        product = db.session.get(
            Product,
            product_id
        )

        if not product:
            abort(404)

        try:
            ProductRepository.delete(product)

            flash(
                "Product removed from the catalog.",
                "success"
            )

        except Exception:
            db.session.rollback()
            app.logger.exception("Product deletion failed.")

            flash(
                "Could not delete product.",
                "danger"
            )

        return redirect(url_for("admin"))

    # --------------------------------------------------
    # ADMIN: CHANGE ORDER STATUS
    # --------------------------------------------------

    @app.route(
        "/admin/order/<int:order_id>/status",
        methods=["POST"]
    )
    @admin_required
    def admin_update_order(order_id):
        new_status = request.form.get(
            "status",
            ""
        ).strip().lower()

        try:
            OrderService.change_status(
                order_id,
                new_status
            )

            flash(
                "Order status updated.",
                "success"
            )

        except ValueError as error:
            db.session.rollback()
            flash(str(error), "danger")

        except Exception:
            db.session.rollback()
            app.logger.exception("Order status update failed.")

            flash(
                "Could not update order status.",
                "danger"
            )

        return redirect(url_for("admin"))

    # --------------------------------------------------
    # ERROR HANDLERS
    # --------------------------------------------------

    @app.errorhandler(403)
    def forbidden(error):
        return render_template(
            "base.html",
            error_message="You do not have permission to access this page."
        ), 403

    @app.errorhandler(404)
    def not_found(error):
        return render_template(
            "base.html",
            error_message="The requested page could not be found."
        ), 404

    @app.errorhandler(413)
    def file_too_large(error):
        flash(
            "Image file is too large. Maximum size is 5 MB.",
            "danger"
        )

        return redirect(
            request.referrer or url_for("admin")
        )

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=True
    )

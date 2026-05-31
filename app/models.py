from datetime import datetime
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from .extensions import db, login_manager

booking_snacks = db.Table(
    "booking_snacks",
    db.Column("booking_id", db.Integer, db.ForeignKey("booking.id"), primary_key=True),
    db.Column("snack_order_id", db.Integer, db.ForeignKey("snack_order.id"), primary_key=True)
)

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="customer")
    language_pref = db.Column(db.String(20), default="en")
    bookings = db.relationship("Booking", backref="user", lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class Movie(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(120), nullable=False)
    description = db.Column(db.Text, nullable=False)
    duration = db.Column(db.Integer, nullable=False)
    rating = db.Column(db.String(10), nullable=False)
    language = db.Column(db.String(50), nullable=False)
    genre = db.Column(db.String(80), nullable=False)
    poster_url = db.Column(db.String(255), nullable=False)
    shows = db.relationship("Show", backref="movie", cascade="all, delete-orphan")

class Hall(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    rows = db.Column(db.Integer, default=6)
    cols = db.Column(db.Integer, default=8)
    seats = db.relationship("Seat", backref="hall", cascade="all, delete-orphan")
    shows = db.relationship("Show", backref="hall", cascade="all, delete-orphan")

class Seat(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    hall_id = db.Column(db.Integer, db.ForeignKey("hall.id"), nullable=False)
    seat_code = db.Column(db.String(10), nullable=False)
    seat_type = db.Column(db.String(20), nullable=False)  # standard, premium, vip
    row_label = db.Column(db.String(2), nullable=False)
    col_number = db.Column(db.Integer, nullable=False)

class Show(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    movie_id = db.Column(db.Integer, db.ForeignKey("movie.id"), nullable=False)
    hall_id = db.Column(db.Integer, db.ForeignKey("hall.id"), nullable=False)
    show_time = db.Column(db.DateTime, nullable=False)
    base_price = db.Column(db.Float, nullable=False, default=150.0)
    bookings = db.relationship("Booking", backref="show", cascade="all, delete-orphan")

class Snack(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    price = db.Column(db.Float, nullable=False)
    image_url = db.Column(db.String(255), nullable=False)

class DiscountCode(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    code = db.Column(db.String(30), unique=True, nullable=False)
    percent = db.Column(db.Float, nullable=False, default=0.0)
    applies_to = db.Column(db.String(20), default="all")  # tickets, food, all
    active = db.Column(db.Boolean, default=True)


class Booking(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    show_id = db.Column(db.Integer, db.ForeignKey("show.id"), nullable=False)
    seats_csv = db.Column(db.String(255), nullable=False)
    seat_total = db.Column(db.Float, nullable=False)
    snack_total = db.Column(db.Float, nullable=False, default=0.0)
    discount_amount = db.Column(db.Float, nullable=False, default=0.0)
    total_amount = db.Column(db.Float, nullable=False)
    status = db.Column(db.String(30), default="confirmed")
    transaction_id = db.Column(db.String(80), nullable=False)
    qr_payload = db.Column(db.Text, nullable=True)
    parking_required = db.Column(db.Boolean, default=False)
    vehicle_type = db.Column(db.String(30), nullable=True)
    vehicle_number = db.Column(db.String(40), nullable=True)
    parking_slot = db.Column(db.String(30), nullable=True)
    parking_fee = db.Column(db.Float, nullable=False, default=0.0)
    parking_qr_payload = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    snack_orders = db.relationship("SnackOrder", backref="booking", cascade="all, delete-orphan")

class SnackOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    booking_id = db.Column(db.Integer, db.ForeignKey("booking.id"), nullable=False)
    snack_id = db.Column(db.Integer, db.ForeignKey("snack.id"), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Float, nullable=False)
    snack = db.relationship("Snack")

class Notification(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    recipient = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(30), default="info")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)


class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    movie_id = db.Column(db.Integer, db.ForeignKey("movie.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    comment = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class PasswordResetOTP(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False, index=True)
    otp_code = db.Column(db.String(10), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

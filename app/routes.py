from datetime import datetime
import json, uuid, os, random
from functools import wraps
from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, current_app
from flask_login import login_user, logout_user, login_required, current_user
from sqlalchemy import func
from werkzeug.utils import secure_filename

from .extensions import db
from .models import User, Movie, Hall, Seat, Show, Snack, DiscountCode, Booking, SnackOrder, Notification, Review, PasswordResetOTP
from .utils import dynamic_price, recommended_movies_for_user, seats_taken_for_show, translate
from .ticketing import create_ticket_pdf
from .emailer import send_ticket_email

main_bp = Blueprint("main", __name__)

ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != "admin":
            flash("Admin access required.", "danger")
            return redirect(url_for("main.login"))
        return fn(*args, **kwargs)
    return wrapper

@main_bp.context_processor
def inject_globals():
    lang = current_user.language_pref if current_user.is_authenticated else "en"
    return {"tr": lambda key: translate(key, lang)}

@main_bp.route("/")
def home():
    return render_template("home.html")

@main_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        if email == "admin@cineverse.com":
            flash("This email is reserved for admin login.", "danger")
            return redirect(url_for("main.register"))
        if User.query.filter_by(email=email).first():
            flash("Email already exists.", "danger")
            return redirect(url_for("main.register"))

        user = User(
            name=request.form["name"].strip(),
            email=email,
            language_pref=request.form.get("language_pref", "en"),
            role="customer"
        )
        user.set_password(request.form["password"].strip())
        db.session.add(user)
        db.session.commit()
        flash("Registration successful. Please login.", "success")
        return redirect(url_for("main.login"))
    return render_template("auth_register.html")

@main_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"].strip()

        user = User.query.filter_by(email=email).first()
        if not user or not user.check_password(password):
            flash("Invalid credentials.", "danger")
            return render_template("auth_login.html")

        if email == "admin@cineverse.com":
            if user.role != "admin":
                flash("Admin account configuration error.", "danger")
                return render_template("auth_login.html")
            login_user(user)
            flash("Admin login successful.", "success")
            return redirect(url_for("main.admin_dashboard"))

        if user.role != "customer":
            flash("Only registered customers can use customer portal.", "danger")
            return render_template("auth_login.html")

        login_user(user)
        flash("Customer login successful.", "success")
        return redirect(url_for("main.customer_dashboard"))
    return render_template("auth_login.html")


@main_bp.route("/forgot-password", methods=["GET", "POST"])
def forgot_password():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        user = User.query.filter_by(email=email).first()
        if not user:
            flash("No account found for that email.", "danger")
            return render_template("auth_forgot_password.html")
        PasswordResetOTP.query.filter_by(email=email).delete()
        otp = "".join(random.choices("0123456789", k=6))
        db.session.add(PasswordResetOTP(email=email, otp_code=otp))
        db.session.commit()
        flash(f"Demo OTP generated: {otp}", "success")
        return redirect(url_for("main.reset_password"))
    return render_template("auth_forgot_password.html")

@main_bp.route("/reset-password", methods=["GET", "POST"])
def reset_password():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        otp = request.form["otp_code"].strip()
        new_password = request.form["new_password"].strip()
        entry = PasswordResetOTP.query.filter_by(email=email, otp_code=otp).order_by(PasswordResetOTP.created_at.desc()).first()
        user = User.query.filter_by(email=email).first()
        if not entry or not user:
            flash("Invalid email or OTP.", "danger")
            return render_template("auth_reset_password.html")
        user.set_password(new_password)
        PasswordResetOTP.query.filter_by(email=email).delete()
        db.session.commit()
        flash("Password changed successfully. Please login.", "success")
        return redirect(url_for("main.login"))
    return render_template("auth_reset_password.html")

@main_bp.route("/movie/<int:movie_id>/review", methods=["POST"])
@login_required
def add_review(movie_id):
    if current_user.role != "customer":
        return redirect(url_for("main.admin_dashboard"))
    movie = Movie.query.get_or_404(movie_id)
    rating = int(request.form["rating"])
    comment = request.form.get("comment", "").strip()
    review = Review(movie_id=movie.id, user_id=current_user.id, rating=rating, comment=comment)
    db.session.add(review)
    db.session.commit()
    flash("Review added successfully.", "success")
    return redirect(url_for("main.movie_detail", movie_id=movie.id))


@main_bp.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.", "info")
    return redirect(url_for("main.home"))

@main_bp.route("/customer/dashboard")
@login_required
def customer_dashboard():
    if current_user.role != "customer":
        return redirect(url_for("main.admin_dashboard"))
    shows = Show.query.order_by(Show.show_time.asc()).all()
    recommendations = recommended_movies_for_user(current_user)
    return render_template("customer/dashboard.html", shows=shows, recommendations=recommendations)

@main_bp.route("/movies")
@login_required
def movies():
    if current_user.role == "admin":
        return redirect(url_for("main.admin_dashboard"))
    movies = Movie.query.order_by(Movie.title.asc()).all()
    return render_template("customer/movies.html", movies=movies)

@main_bp.route("/movie/<int:movie_id>")
@login_required
def movie_detail(movie_id):
    if current_user.role == "admin":
        return redirect(url_for("main.admin_dashboard"))
    movie = Movie.query.get_or_404(movie_id)
    reviews = Review.query.filter_by(movie_id=movie.id).order_by(Review.created_at.desc()).all()
    avg = 0
    if reviews:
        avg = round(sum(r.rating for r in reviews) / len(reviews), 1)
    return render_template("customer/movie_detail.html", movie=movie, reviews=reviews, avg_rating=avg)

@main_bp.route("/show/<int:show_id>/book", methods=["GET", "POST"])
@login_required
def book_show(show_id):
    if current_user.role != "customer":
        return redirect(url_for("main.admin_dashboard"))

    show = Show.query.get_or_404(show_id)
    hall_seats = Seat.query.filter_by(hall_id=show.hall_id).order_by(Seat.row_label, Seat.col_number).all()
    taken = seats_taken_for_show(show.id)
    snacks = Snack.query.all()
    seat_prices = {seat.seat_code: dynamic_price(show, seat.seat_type) for seat in hall_seats}

    if request.method == "POST":
        selected_seats = request.form.getlist("selected_seats")
        snack_ids = request.form.getlist("snack_id")
        snack_qtys = request.form.getlist("snack_qty")
        code = request.form.get("discount_code", "").strip().upper()

        card_name = request.form.get("card_name", "").strip()
        card_number = request.form.get("card_number", "").strip()
        expiry = request.form.get("expiry", "").strip()
        cvv = request.form.get("cvv", "").strip()

        if not selected_seats:
            flash("Select at least one seat.", "danger")
            return redirect(url_for("main.book_show", show_id=show.id))

        if not (card_name and card_number and expiry and cvv):
            flash("Enter payment details before confirming booking.", "danger")
            return redirect(url_for("main.book_show", show_id=show.id))

        if len(card_number.replace(" ", "")) < 12 or len(cvv) < 3:
            flash("Payment details look invalid.", "danger")
            return redirect(url_for("main.book_show", show_id=show.id))

        if any(seat in taken for seat in selected_seats):
            flash("One or more seats were just booked by another user.", "danger")
            return redirect(url_for("main.book_show", show_id=show.id))

        seat_total = sum(seat_prices[s] for s in selected_seats)
        snack_total = 0
        snack_payload = []

        for sid, qty in zip(snack_ids, snack_qtys):
            qty = int(qty or 0)
            if qty > 0:
                snack = Snack.query.get(int(sid))
                subtotal = snack.price * qty
                snack_total += subtotal
                snack_payload.append((snack, qty, subtotal))

        parking_required = request.form.get("parking_required") == "on"
        vehicle_type = request.form.get("vehicle_type", "").strip()
        vehicle_number = request.form.get("vehicle_number", "").strip().upper()
        parking_fee = 0
        parking_slot = None
        parking_qr_payload = None

        if parking_required:
            if not vehicle_type or not vehicle_number:
                flash("Enter vehicle details for parking.", "danger")
                return redirect(url_for("main.book_show", show_id=show.id))
            parking_fee_map = {"bike": 30, "car": 80, "suv": 120}
            parking_fee = parking_fee_map.get(vehicle_type.lower(), 50)
            slot_prefix = {"bike": "B", "car": "C", "suv": "S"}.get(vehicle_type.lower(), "P")
            parking_slot = f"{slot_prefix}-{random.randint(11, 99)}"
            parking_qr_payload = json.dumps({
                "type": "parking",
                "movie": show.movie.title,
                "showtime": show.show_time.strftime("%Y-%m-%d %H:%M"),
                "vehicle_type": vehicle_type,
                "vehicle_number": vehicle_number,
                "parking_slot": parking_slot
            })

        discount_amount = 0
        if code:
            discount = DiscountCode.query.filter_by(code=code, active=True).first()
            if discount:
                applicable_total = 0
                if discount.applies_to in ("all", "tickets"):
                    applicable_total += seat_total
                if discount.applies_to in ("all", "food"):
                    applicable_total += snack_total
                discount_amount = round(applicable_total * discount.percent / 100, 2)
            else:
                flash("Invalid discount code. Continuing without discount.", "warning")

        total = round(seat_total + snack_total + parking_fee - discount_amount, 2)
        transaction_id = "TXN-" + uuid.uuid4().hex[:10].upper()
        qr_data = {
            "movie": show.movie.title,
            "showtime": show.show_time.strftime("%Y-%m-%d %H:%M"),
            "seats": ",".join(selected_seats),
            "transaction_id": transaction_id
        }
        if parking_required:
            qr_data["parking"] = {
                "vehicle_type": vehicle_type,
                "vehicle_number": vehicle_number,
                "parking_slot": parking_slot,
                "parking_fee": parking_fee
            }
        qr_payload = json.dumps(qr_data)

        booking = Booking(
            user=current_user,
            show=show,
            seats_csv=",".join(selected_seats),
            seat_total=seat_total,
            snack_total=snack_total,
            discount_amount=discount_amount,
            total_amount=total,
            transaction_id=transaction_id,
            qr_payload=qr_payload,
            status="confirmed",
            parking_required=parking_required,
            vehicle_type=vehicle_type or None,
            vehicle_number=vehicle_number or None,
            parking_slot=parking_slot,
            parking_fee=parking_fee,
            parking_qr_payload=parking_qr_payload
        )
        db.session.add(booking)
        db.session.flush()

        for snack, qty, subtotal in snack_payload:
            db.session.add(SnackOrder(booking=booking, snack=snack, quantity=qty, subtotal=subtotal))

        db.session.add(Notification(
            recipient=current_user.email,
            message=f"Booking confirmed for {show.movie.title} - {booking.seats_csv}",
            category="booking"
        ))
        db.session.commit()

        output_dir = os.path.join(current_app.root_path, "generated")
        pdf_path, qr_path = create_ticket_pdf(booking, show.movie.title, show.show_time, output_dir)
        send_ticket_email(
            current_user.email,
            "Your CineVerse Ticket",
            f"Your booking is confirmed for {show.movie.title}.",
            attachments=[pdf_path, qr_path]
        )
        flash("Payment successful. Ticket generated and notification logged.", "success")
        return redirect(url_for("main.booking_success", booking_id=booking.id))

    return render_template(
        "customer/book_show.html",
        show=show,
        hall_seats=hall_seats,
        taken=taken,
        seat_prices=seat_prices,
        snacks=snacks
    )

@main_bp.route("/booking/<int:booking_id>/success")
@login_required
def booking_success(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id and current_user.role != "admin":
        flash("Unauthorized access.", "danger")
        return redirect(url_for("main.home"))
    return render_template("customer/booking_success.html", booking=booking)

@main_bp.route("/booking/<int:booking_id>/ticket")
@login_required
def download_ticket(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    if booking.user_id != current_user.id and current_user.role != "admin":
        flash("Unauthorized access.", "danger")
        return redirect(url_for("main.home"))
    output_dir = os.path.join(current_app.root_path, "generated")
    pdf_path, _ = create_ticket_pdf(booking, booking.show.movie.title, booking.show.show_time, output_dir)
    return send_file(os.path.abspath(pdf_path), as_attachment=True)

@main_bp.route("/my-bookings")
@login_required
def my_bookings():
    if current_user.role != "customer":
        return redirect(url_for("main.admin_dashboard"))
    bookings = Booking.query.filter_by(user_id=current_user.id).order_by(Booking.created_at.desc()).all()
    return render_template("customer/my_bookings.html", bookings=bookings)

@main_bp.route("/admin/dashboard")
@login_required
@admin_required
def admin_dashboard():
    tickets_sold = db.session.query(func.count(Booking.id)).scalar() or 0
    ticket_revenue = db.session.query(func.sum(Booking.seat_total)).scalar() or 0
    food_revenue = db.session.query(func.sum(Booking.snack_total)).scalar() or 0
    total_revenue = db.session.query(func.sum(Booking.total_amount)).scalar() or 0

    daily = db.session.query(
        func.date(Booking.created_at), func.sum(Booking.total_amount)
    ).group_by(func.date(Booking.created_at)).all()

    top_movies_raw = db.session.query(
        Movie.title, func.count(Booking.id)
    ).join(Show, Show.movie_id == Movie.id).join(Booking, Booking.show_id == Show.id).group_by(Movie.title).order_by(func.count(Booking.id).desc()).limit(5).all()
    top_movie_labels = [row[0] for row in top_movies_raw]
    top_movie_values = [int(row[1]) for row in top_movies_raw]

    notifications = Notification.query.order_by(Notification.created_at.desc()).limit(10).all()
    return render_template(
        "admin/dashboard.html",
        tickets_sold=tickets_sold,
        ticket_revenue=ticket_revenue,
        food_revenue=food_revenue,
        total_revenue=total_revenue,
        daily=daily,
        notifications=notifications,
        top_movie_labels=top_movie_labels,
        top_movie_values=top_movie_values
    )

@main_bp.route("/admin/movies", methods=["GET", "POST"])
@login_required
@admin_required
def admin_movies():
    if request.method == "POST":
        poster_file = request.files.get("poster_file")
        if not poster_file or poster_file.filename == "":
            flash("Please choose a poster image.", "danger")
            return redirect(url_for("main.admin_movies"))

        if not allowed_file(poster_file.filename):
            flash("Only PNG, JPG, JPEG, or WEBP images are allowed.", "danger")
            return redirect(url_for("main.admin_movies"))

        filename = secure_filename(poster_file.filename)
        upload_dir = os.path.join(current_app.root_path, "static", "uploads")
        os.makedirs(upload_dir, exist_ok=True)
        base, ext = os.path.splitext(filename)
        unique_filename = f"{base}_{uuid.uuid4().hex[:8]}{ext}"
        save_path = os.path.join(upload_dir, unique_filename)
        poster_file.save(save_path)
        poster_url = f"/static/uploads/{unique_filename}"

        movie = Movie(
            title=request.form["title"],
            description=request.form["description"],
            duration=int(request.form["duration"]),
            rating=request.form["rating"],
            language=request.form["language"],
            genre=request.form["genre"],
            poster_url=poster_url,
            trailer_url=request.form.get("trailer_url", "").strip() or None
        )
        db.session.add(movie)
        db.session.flush()

        show = Show(
            movie=movie,
            hall_id=int(request.form["hall_id"]),
            show_time=datetime.strptime(request.form["show_time"], "%Y-%m-%dT%H:%M"),
            base_price=float(request.form["base_price"])
        )
        db.session.add(show)
        db.session.commit()
        flash("Movie and show added.", "success")
        return redirect(url_for("main.admin_movies"))

    movies = Movie.query.order_by(Movie.id.desc()).all()
    halls = Hall.query.order_by(Hall.name.asc()).all()
    return render_template("admin/movies.html", movies=movies, halls=halls)

@main_bp.route("/admin/movie/<int:movie_id>/delete")
@login_required
@admin_required
def delete_movie(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    if movie.poster_url and movie.poster_url.startswith("/static/uploads/"):
        file_path = os.path.join(current_app.root_path, movie.poster_url.lstrip("/"))
        if os.path.exists(file_path):
            try:
                os.remove(file_path)
            except OSError:
                pass
    db.session.delete(movie)
    db.session.commit()
    flash("Movie deleted.", "info")
    return redirect(url_for("main.admin_movies"))

@main_bp.route("/admin/food", methods=["GET", "POST"])
@login_required
@admin_required
def admin_food():
    if request.method == "POST":
        snack = Snack(
            name=request.form["name"].strip(),
            price=float(request.form["price"]),
            image_url=request.form["image_url"].strip()
        )
        db.session.add(snack)
        db.session.commit()
        flash("Food item added.", "success")
        return redirect(url_for("main.admin_food"))
    snacks = Snack.query.order_by(Snack.id.desc()).all()
    return render_template("admin/food.html", snacks=snacks)

@main_bp.route("/admin/food/<int:snack_id>/delete")
@login_required
@admin_required
def delete_food(snack_id):
    snack = Snack.query.get_or_404(snack_id)
    db.session.delete(snack)
    db.session.commit()
    flash("Food item deleted.", "info")
    return redirect(url_for("main.admin_food"))

@main_bp.route("/admin/halls", methods=["GET", "POST"])
@login_required
@admin_required
def admin_halls():
    if request.method == "POST":
        hall = Hall(name=request.form["name"], rows=int(request.form["rows"]), cols=int(request.form["cols"]))
        db.session.add(hall)
        db.session.commit()
        for r in range(hall.rows):
            row_label = chr(65 + r)
            for c in range(1, hall.cols + 1):
                seat_type = "standard"
                if r in (2, 3):
                    seat_type = "premium"
                if r == hall.rows - 1:
                    seat_type = "vip"
                db.session.add(Seat(hall=hall, seat_code=f"{row_label}{c}", seat_type=seat_type, row_label=row_label, col_number=c))
        db.session.commit()
        flash("Hall created with seating layout.", "success")
        return redirect(url_for("main.admin_halls"))
    halls = Hall.query.all()
    return render_template("admin/halls.html", halls=halls)

@main_bp.route("/admin/bookings")
@login_required
@admin_required
def admin_bookings():
    bookings = Booking.query.order_by(Booking.created_at.desc()).all()
    return render_template("admin/bookings.html", bookings=bookings)

@main_bp.route("/admin/booking/<int:booking_id>/cancel")
@login_required
@admin_required
def cancel_booking(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    booking.status = "cancelled"
    db.session.add(Notification(
        recipient=booking.user.email,
        message=f"Booking cancelled for {booking.show.movie.title} - {booking.seats_csv}",
        category="cancellation"
    ))
    db.session.commit()
    flash("Booking cancelled and notification logged.", "warning")
    return redirect(url_for("main.admin_bookings"))

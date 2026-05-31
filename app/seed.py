from .extensions import db
from .models import User, Hall, Seat, Snack, DiscountCode

def seed_hall(hall):
    if hall.seats:
        return
    for r in range(hall.rows):
        row_label = chr(65 + r)
        for c in range(1, hall.cols + 1):
            seat_type = "standard"
            if r in (2, 3):
                seat_type = "premium"
            if r == hall.rows - 1:
                seat_type = "vip"
            db.session.add(Seat(
                hall=hall,
                seat_code=f"{row_label}{c}",
                seat_type=seat_type,
                row_label=row_label,
                col_number=c
            ))

def seed_data():
    if User.query.first():
        return

    admin = User(name="Admin", email="admin@cineverse.com", role="admin", language_pref="en")
    admin.set_password("admin123")
    user = User(name="Sample User", email="user@cineverse.com", role="customer", language_pref="ta")
    user.set_password("user123")

    hall1 = Hall(name="Audi 1", rows=6, cols=8)
    hall2 = Hall(name="Audi 2", rows=7, cols=9)
    db.session.add_all([admin, user, hall1, hall2])
    db.session.commit()

    seed_hall(hall1)
    seed_hall(hall2)

    snacks = [
        Snack(name="Popcorn Combo", price=180, image_url="https://images.unsplash.com/photo-1585647347483-22b66260dfff?auto=format&fit=crop&w=600&q=80"),
        Snack(name="Nachos", price=140, image_url="https://images.unsplash.com/photo-1513456852971-30c0b8199d4d?auto=format&fit=crop&w=600&q=80"),
        Snack(name="Cold Drink", price=90, image_url="https://images.unsplash.com/photo-1543253687-c931c8e01820?auto=format&fit=crop&w=600&q=80"),
    ]
    db.session.add_all(snacks)

    codes = [
        DiscountCode(code="SAVE10", percent=10, applies_to="all", active=True),
        DiscountCode(code="FOOD20", percent=20, applies_to="food", active=True),
        DiscountCode(code="TICKET15", percent=15, applies_to="tickets", active=True)
    ]
    db.session.add_all(codes)
    db.session.commit()

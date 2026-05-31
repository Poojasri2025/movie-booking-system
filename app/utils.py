from datetime import datetime
from collections import Counter
from .models import Booking, Show, Movie

LANG = {
    "en": {
        "home": "Home",
        "movies": "Movies",
        "book_now": "Book Now",
        "dashboard": "Dashboard",
        "logout": "Logout"
    },
    "ta": {
        "home": "முகப்பு",
        "movies": "திரைப்படங்கள்",
        "book_now": "இப்போது பதிவு செய்",
        "dashboard": "டாஷ்போர்டு",
        "logout": "வெளியேறு"
    }
}

def translate(key, lang="en"):
    return LANG.get(lang, LANG["en"]).get(key, key)

def dynamic_price(show, seat_type):
    hour = show.show_time.hour
    multiplier = 1.0
    if seat_type == "premium":
        multiplier += 0.30
    elif seat_type == "vip":
        multiplier += 0.65
    if hour >= 18:
        multiplier += 0.20
    return round(show.base_price * multiplier, 2)

def recommended_movies_for_user(user):
    if not user or not user.bookings:
        return Movie.query.limit(4).all()

    genres = []
    for b in user.bookings:
        genres.append(b.show.movie.genre)

    top_genre = Counter(genres).most_common(1)[0][0]
    booked_movie_ids = [b.show.movie.id for b in user.bookings]
    recs = Movie.query.filter(Movie.genre == top_genre, ~Movie.id.in_(booked_movie_ids)).limit(4).all()
    return recs or Movie.query.limit(4).all()

def seats_taken_for_show(show_id):
    taken = set()
    bookings = Booking.query.filter_by(show_id=show_id, status="confirmed").all()
    for booking in bookings:
        for seat in booking.seats_csv.split(","):
            taken.add(seat.strip())
    return taken

# Movie Booking Management System

## Quick setup

1. Create database `movie_booking_db`
2. Copy `.env.example` to `.env`
3. Install:
   ```bash
   pip install -r requirements.txt
   ```
4. Run:
   ```bash
   python run.py
   ```

## Demo logins
Admin only:
- admin@cineverse.com
- admin123

Customer:
- Register new account first
- Then login with your registered email and password

## Notes
- Starting page opens as a login access page.
- Admin login goes only to admin dashboard.
- Registered customers login to customer dashboard.
- Add movies from **Admin > Manage Movies**
- Upload poster image directly from laptop.
- Manage snacks/food from **Admin > Manage Food**


## Parking
- Parking can be added during booking.
- QR payload includes vehicle number and parking slot.
- If you upgraded from an older zip, recreate the database for safest setup.

- Receipt PDF redesigned with cleaner alignment and parking pass section.

- Payment flow fixed with cleaner one-QR receipt design.

- Added trailer preview, user ratings & reviews, admin bar chart, OTP reset flow, forgot password flow.

- Fixed ratings and reviews relationship issue.

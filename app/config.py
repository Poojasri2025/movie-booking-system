import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
    DB_ENGINE = os.getenv("DB_ENGINE", "mysql").lower()

    if DB_ENGINE == "postgres":
        SQLALCHEMY_DATABASE_URI = (
            f"postgresql+psycopg2://{os.getenv('DB_USER', 'postgres')}:"
            f"{os.getenv('DB_PASSWORD', '')}@{os.getenv('DB_HOST', 'localhost')}:"
            f"{os.getenv('DB_PORT', '5432')}/{os.getenv('DB_NAME', 'movie_booking_db')}"
        )
    else:
        SQLALCHEMY_DATABASE_URI = (
            f"mysql+pymysql://{os.getenv('DB_USER', 'root')}:"
            f"{os.getenv('DB_PASSWORD', '')}@{os.getenv('DB_HOST', 'localhost')}:"
            f"{os.getenv('DB_PORT', '3306')}/{os.getenv('DB_NAME', 'movie_booking_db')}"
        )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    MAIL_SENDER = os.getenv("MAIL_SENDER", "noreply@example.com")
    SMTP_HOST = os.getenv("SMTP_HOST", "")
    SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))
    SMTP_USER = os.getenv("SMTP_USER", "")
    SMTP_PASSWORD = os.getenv("SMTP_PASSWORD", "")
    USE_TLS = os.getenv("USE_TLS", "true").lower() == "true"
    GENERATED_DIR = "app/generated"

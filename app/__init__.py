from flask import Flask
from sqlalchemy import text
from .config import Config
from .extensions import db, login_manager
from .seed import seed_data

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    db.init_app(app)
    login_manager.init_app(app)

    from .routes import main_bp
    app.register_blueprint(main_bp)

    with app.app_context():
        db.create_all()
        try:
            cols = []
            try:
                cols = [row[0] for row in db.session.execute(text("SHOW COLUMNS FROM booking")).fetchall()]
            except Exception:
                cols = []
            upgrades = {
                "parking_required": "ALTER TABLE booking ADD COLUMN parking_required BOOLEAN DEFAULT FALSE",
                "vehicle_type": "ALTER TABLE booking ADD COLUMN vehicle_type VARCHAR(30) NULL",
                "vehicle_number": "ALTER TABLE booking ADD COLUMN vehicle_number VARCHAR(40) NULL",
                "parking_slot": "ALTER TABLE booking ADD COLUMN parking_slot VARCHAR(30) NULL",
                "parking_fee": "ALTER TABLE booking ADD COLUMN parking_fee FLOAT DEFAULT 0",
                "parking_qr_payload": "ALTER TABLE booking ADD COLUMN parking_qr_payload TEXT NULL",
            }
            for col, ddl in upgrades.items():
                if col not in cols:
                    db.session.execute(text(ddl))
            db.session.commit()
        except Exception:
            db.session.rollback()
        seed_data()

    return app

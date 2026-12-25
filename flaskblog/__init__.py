import logging
import sys
import traceback

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate, upgrade
from flask_bcrypt import Bcrypt
from flask_login import LoginManager
from flask_mail import Mail
from flaskblog.config import Config

logger = logging.getLogger(__name__)


db = SQLAlchemy()
migrate = Migrate()
bcrypt = Bcrypt()
login_manager = LoginManager()
login_manager.login_view = 'users.login'
login_manager.login_message_category = 'info'
mail = Mail()



def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    bcrypt.init_app(app)
    login_manager.init_app(app)
    mail.init_app(app)
    migrate.init_app(app, db)

    # Register blueprints
    from flaskblog.users.routes import users
    from flaskblog.posts.routes import posts
    from flaskblog.main.routes import main
    from flaskblog.errors.handlers import errors

    app.register_blueprint(users)
    app.register_blueprint(posts)
    app.register_blueprint(main)
    app.register_blueprint(errors)

    # Auto-run DB migrations on startup so tables are created/updated
    # automatically on Render without needing the paid Shell feature.
    # Skipped in TESTING mode so tests use their isolated database.
    if not app.config.get('TESTING'):
        with app.app_context():
            try:
                upgrade()
                print("[BLOGIFY] flask db upgrade completed.", file=sys.stderr, flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"[BLOGIFY] flask db upgrade FAILED: {e}", file=sys.stderr, flush=True)
                traceback.print_exc(file=sys.stderr)
                sys.stderr.flush()

            # Ensure all model tables exist even if alembic_version is stamped
            # ahead of missing tables (e.g. an out-of-sync database).
            # create_all() uses checkfirst=True and never modifies existing data.
            try:
                db.create_all()
                print("[BLOGIFY] db.create_all() check completed.", file=sys.stderr, flush=True)
            except Exception as e:  # noqa: BLE001
                print(f"[BLOGIFY] db.create_all() FAILED: {e}", file=sys.stderr, flush=True)
                traceback.print_exc(file=sys.stderr)
                sys.stderr.flush()

    return app


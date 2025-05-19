from flask import Flask
from .extensions import db, migrate, jwt, cors
from config import config
from app.api import register_blueprints

def create_app(config_name='dev'):
    app = Flask(__name__)
    app.config.from_object(config[config_name])

    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    cors.init_app(app)

    register_blueprints(app)

    return app

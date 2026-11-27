from flask import Flask

from graph_platform.web import web


def create_app() -> Flask:
    app = Flask(__name__, static_folder=None)
    app.register_blueprint(web)
    return app

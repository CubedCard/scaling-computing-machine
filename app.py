from flask import Flask

from profile_data import load_profile
from routes.pages import register_routes


def create_app():
    app = Flask(__name__)
    register_routes(app, load_profile(app.root_path, app.instance_path))
    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)

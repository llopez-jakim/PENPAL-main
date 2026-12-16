"""Run the PenPal REST API.

From the project folder:  python -m BACKEND.server
(The desktop app starts it for you.)
"""
import logging

from BACKEND.penpal_api import create_app
from BACKEND.penpal_api.config import Config


def main():
    logging.basicConfig(level=logging.INFO)
    config = Config.from_env()
    app = create_app(config)
    # Fails fast (and the desktop app shows an error) if MySQL is off or the DB is missing.
    app.extensions["penpal_db"].ensure_schema()
    # use_reloader=False keeps it one process, so closing the app also stops the server.
    app.run(host=config.host, port=config.port, debug=config.debug, use_reloader=False)


if __name__ == "__main__":
    main()

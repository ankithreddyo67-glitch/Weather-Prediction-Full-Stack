import os


def database_options():
    return {
        "host": os.getenv("WEATHER_DB_HOST", "127.0.0.1"),
        "port": int(os.getenv("WEATHER_DB_PORT", "3306")),
        "user": os.getenv("WEATHER_DB_USER", "weather_app"),
        "password": os.getenv("WEATHER_DB_PASSWORD", ""),
        "database": os.getenv("WEATHER_DB_NAME", "weather_prediction"),
        "connection_timeout": 5,
    }

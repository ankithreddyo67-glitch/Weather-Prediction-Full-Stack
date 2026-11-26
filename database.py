from settings import database_options


def connect():
    import mysql.connector

    return mysql.connector.connect(**database_options())


def save_prediction(source, observation, prediction):
    with connect() as connection:
        with connection.cursor() as cursor:
            cursor.execute(
                """INSERT INTO predictions
                   (dataset_name, temperature, humidity, rainfall,
                    predicted_temperature, predicted_humidity, predicted_rainfall)
                   VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                (source, *observation, *prediction),
            )
        connection.commit()


def recent_predictions():
    with connect() as connection:
        with connection.cursor(dictionary=True) as cursor:
            cursor.execute(
                """SELECT dataset_name, predicted_temperature, predicted_humidity,
                          predicted_rainfall, created_at
                   FROM predictions ORDER BY id DESC LIMIT 10"""
            )
            results = cursor.fetchall()
    for row in results:
        row["created_at"] = row["created_at"].isoformat(sep=" ", timespec="seconds")
    return results




from database import connect


def main():
    try:
        with connect() as connection:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) FROM predictions")
                (count,) = cursor.fetchone()
    except Exception as error:
        print(f"MySQL check failed ({type(error).__name__}): {error}")
        return 1

    print(f"MySQL is reachable. Saved predictions: {count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())


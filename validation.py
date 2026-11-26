LIMITS = ((-90, 65), (0, 100), (0, 10000))


def validate_reading(values):
    if not isinstance(values, list) or len(values) != 3:
        raise ValueError("Supply temperature, humidity and rainfall.")
    for value, (low, high) in zip(values, LIMITS):
        if type(value) not in (int, float) or not low <= value <= high:
            raise ValueError("A weather reading is outside its allowed range.")
    return values




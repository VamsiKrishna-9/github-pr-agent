def add(a, b):
    return round(float(a) + float(b), 2)


def subtract(a, b):
    return a - b


def divide(a, b):
    if b == 0:
        raise ValueError("Error: division by zero")
    return a / b

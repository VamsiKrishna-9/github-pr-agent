def add(a, b):
    return float(a) + float(b)


def subtract(a, b):
    return a - b


def divide(a, b):
    if b == 0:
        return "Error: division by zero"
    return a / b

def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def divide(a, b):
    if b == 0:
        error_msg = "Error: division by zero"
        raise ValueError(error_msg)
    return a / b
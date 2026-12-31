def add(x, y):
    return x + y


def subtract(x, y):
    return x - y


def multiply(x, y):
    return x * y


def divide(x, y):
    if y == 0:
        raise ValueError("cannot divide by zero")
    return x / y


if __name__ == "__main__":
    a = float(input("First number: "))
    operator = input("Operation (+, -, *, /): ").strip()
    b = float(input("Second number: "))

    operations = {"+": add, "-": subtract, "*": multiply, "/": divide}
    try:
        print(operations[operator](a, b))
    except KeyError:
        print("Unknown operation")
    except ValueError as error:
        print(f"Error: {error}")
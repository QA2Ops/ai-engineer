if __name__ == "__main__":
    try:
        number = int(input("Number: "))
        limit = int(input("Table length (default 10): ") or "10")
        for i in range(1, limit + 1):
            print(f"{number} x {i} = {number * i}")
    except ValueError:
        print("Please enter whole numbers")

if __name__ == "__main__":
    language = input("Language (Arabic / English / Portuguese): ").strip().lower()
    name = input("Name: ").strip()

    greetings = {
        "arabic": f"مرحبا، {name}!",
        "english": f"Hello, {name}!",
        "portuguese": f"Olá, {name}!",
    }
    print(greetings.get(language, "Language not supported"))

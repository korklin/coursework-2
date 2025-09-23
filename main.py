from src.utils import user_interaction

if __name__ == "__main__":
    try:
        user_interaction()
    except KeyboardInterrupt:
        print("\nПрервано пользователем.")
        
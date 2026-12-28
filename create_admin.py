from getpass import getpass

from app.models.user import get_user_by_username, create_user


def main():

    print("=== Create Administrator Account ===")

    username = input("Enter admin username: ").strip()

    if not username:
        print("Username cannot be empty.")
        raise SystemExit(1)

    if get_user_by_username(username):
        print("This username already exists.")
        raise SystemExit(1)

    password = getpass("Enter admin password (minimum 12 characters): ")
    confirm_password = getpass("Confirm admin password: ")

    if password != confirm_password:
        print("Passwords do not match.")
        raise SystemExit(1)

    try:
        create_user(username, password, role="Admin")
        print("Administrator account created successfully!")

    except ValueError as error:
        print(f"Account creation failed: {error}")
        raise SystemExit(1)

    except Exception:
        print("An unexpected error occurred while creating the account.")
        raise SystemExit(1)


if __name__ == "__main__":
    main()
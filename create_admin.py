from getpass import getpass

from app.models.user import get_user_by_username, create_user


print("=== Create Administrator Account ===")

username = input("Enter admin username: ").strip()

if not username:
    print("Username cannot be empty.")
    raise SystemExit

if get_user_by_username(username):
    print("This username already exists.")
    raise SystemExit

password = getpass("Enter admin password (minimum 12 characters): ")
confirm_password = getpass("Confirm admin password: ")

if len(password) < 12:
    print("Password must contain at least 12 characters.")
    raise SystemExit

if password != confirm_password:
    print("Passwords do not match.")
    raise SystemExit

create_user(username, password)

print("Administrator account created successfully!")
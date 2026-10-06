from getpass import getpass


from backend.database.database import get_connection
from backend.services.auth_service import hash_password

#EMAIL VALIDATION

def is_valid_email(email):
    """
    Basic email validation.
    """

    return (
        "@" in email
        and "." in email.split("@")[-1]
        and " " not in email
    )

#Crete Admin

def create_admin():
    print("=" * 38)
    print("WEATHER CROP RECOMMENDATION")
    print("ADMIN SETUP")
    print("=" * 38)
    
    name = input("Admin Name: ").strip()

    if not name:
        print("Error: Admin name is Required.")
        
        return
    
    email = input("Admin Email :").strip().lower()
    if not email:
        print("Error : AAdmin Email Is Required.")
        
        return

    if not is_valid_email(email):
        print("Error: Please Enter A valid Email Address.")
        return

    password = getpass("Admin Password : ")

    if len(password) < 8:
        print("Error : Password Do Not Match.")
        return

    confirm_password = getpass("Confirm Password: ")

    if password != confirm_password:
        print("Error: Password DO Not Match.")
        return

    password_hash = hash_password(password)

    connection = get_connection()

    try:
        #only one admin allowed

        admin_count = connection.execute(
            "SELECT COUNT(*) AS total FROM admins"
        ).fetchone()

        if admin_count["total"] >= 1:
            print("\nError : Admin Account Already Exists.")
            print("Only One Admin Account Is Allowed.")
            return
        #check wheter the admin email already exists

        existing_admin = connection.execute(
            """
            SELECT id
            FROM admins
            WHERE email = ?
            """,
            (email,)
        ).fetchone()

        if existing_admin:
            print("\n Error : An Admin With This EMail Already exists.")

            return

        #insert new Admin
        connection.execute(
            """
            INSERT INTO admins (
            name,email,password_hash
            )
            VALUES (?,?,?)
            """,
            (name,email,password_hash)
        )
        connection.commit()

        print("=" * 40)
        print("Admin Account Created Successfully !")
        print("=" * 40)
        print(f"Admin Name : {name}")
        print(f"Admin Email: {email}")

    except Exception as error:
        connection.rollback()

        print("\nDatabase Error:")
        print(error)
    finally:
        connection.close()

#program Enter Point

if __name__ == "__main__":
    create_admin()





    
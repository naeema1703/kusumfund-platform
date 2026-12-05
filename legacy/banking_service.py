import random

users = []

while True:
    print("===================================================")
    print("WELCOME TO UMMULKUSUM EMERGENCY FINANCIAL SERVICE")
    print("===================================================")
    print("===========================================")
    print("1.REGISTER\n2.LOGIN\n3.EXIT")
    print("===========================================")

    option = input("Select an option: ")
    if option == "1":
        print("\nYou selected register\nStart your registration process")

        name = input("Enter your full name: ").strip()
        email_address = input("Enter your email address: ").strip().lower()

        # Check that the name and email are not empty
        if not name or not email_address:
            print("Name and email address cannot be empty.")
            continue

        # Check whether the email already exists
        email_exists = False

        for user in users:
            if user["email_address"] == email_address:
                email_exists = True
                break

        if email_exists:
            print("This email address is already registered.")
            continue

        app_pin = input("Create your app PIN: ")
        confirm_pin = input("Confirm your PIN: ")

        if not app_pin.isdigit() or len(app_pin) != 4:
            print("PIN must contain exactly 4 digits.")
            continue

        if app_pin != confirm_pin:
            print("PIN does not match.")
            continue

        account_number = str(random.randint(1000000000, 9999999999))

        user = {
            "name": name,
            "email_address": email_address,
            "app_pin": app_pin,
            "account_number": account_number,
            "balance": 0,
            "transaction_history": []
        }

        users.append(user)

        print("\nRegistration successful!")
        print("Welcome,", name)
        print("Your account number is:", account_number)

    elif option == "2":
        print("================================================================================")
        print("\nYou selected login.\nPlease enter your credentials to access your account.")
        print("================================================================================")

        entered_account_number = input("Enter your account number: ")
        entered_pin = input("Input your app PIN: ")

        found_user = False

        for user in users:
            if user["account_number"] == entered_account_number:
                found_user = True

                if user["app_pin"] == entered_pin:
                    print("\nLogin Successful!")
                    print("Welcome", user["name"])
                else:
                    print("Invalid PIN")

        if found_user == False:
            print("Account number not found")

    elif option == "3":
        print("Thank you for using UMMULKUSUM EMERGENCY FINANCIAL SERVICE")
        break

    else:
        print("Invalid option. Please try again.")

from cryptography.fernet import Fernet
import json
import os
import random
import string
import tkinter as tk
from tkinter import messagebox, simpledialog

# =========================
# MASTER PASSWORD
# =========================

MASTER_PASSWORD = "admin123"

login_window = tk.Tk()
login_window.withdraw()

entered_password = simpledialog.askstring(
    "Login",
    "Enter Master Password:",
    show='*'
)

if entered_password != MASTER_PASSWORD:
    messagebox.showerror("Error", "Wrong Master Password!")
    exit()

# =========================
# GENERATE KEY
# =========================

def generate_key():
    key = Fernet.generate_key()

    with open("secret.key", "wb") as key_file:
        key_file.write(key)

if not os.path.exists("secret.key"):
    generate_key()

# =========================
# LOAD KEY
# =========================

with open("secret.key", "rb") as key_file:
    key = key_file.read()

cipher = Fernet(key)

# =========================
# LOAD PASSWORDS
# =========================

def load_passwords():

    if os.path.exists("passwords.json"):

        with open("passwords.json", "r") as file:
            return json.load(file)

    return []

# =========================
# SAVE PASSWORDS
# =========================

def save_passwords(data):

    with open("passwords.json", "w") as file:
        json.dump(data, file, indent=4)

# =========================
# ADD PASSWORD
# =========================

def add_password():

    website = website_entry.get()
    username = username_entry.get()
    password = password_entry.get()

    if website == "" or username == "" or password == "":
        messagebox.showerror("Error", "All fields are required")
        return

    encrypted_password = cipher.encrypt(
        password.encode()
    ).decode()

    data = load_passwords()

    data.append({
        "website": website,
        "username": username,
        "password": encrypted_password
    })

    save_passwords(data)

    messagebox.showinfo("Success", "Password Saved!")

    website_entry.delete(0, tk.END)
    username_entry.delete(0, tk.END)
    password_entry.delete(0, tk.END)

# =========================
# VIEW PASSWORDS
# =========================

def view_passwords():

    data = load_passwords()

    result_box.delete(1.0, tk.END)

    if not data:
        result_box.insert(tk.END, "No passwords saved.\n")
        return

    for item in data:

        decrypted_password = cipher.decrypt(
            item["password"].encode()
        ).decode()

        result_box.insert(
            tk.END,
            f"Website: {item['website']}\n"
        )

        result_box.insert(
            tk.END,
            f"Username: {item['username']}\n"
        )

        result_box.insert(
            tk.END,
            f"Password: {decrypted_password}\n"
        )

        result_box.insert(
            tk.END,
            "----------------------\n"
        )

# =========================
# SEARCH PASSWORD
# =========================

def search_password():

    search = website_entry.get()

    data = load_passwords()

    result_box.delete(1.0, tk.END)

    found = False

    for item in data:

        if item["website"] == search:

            decrypted_password = cipher.decrypt(
                item["password"].encode()
            ).decode()

            result_box.insert(
                tk.END,
                f"Website: {item['website']}\n"
            )

            result_box.insert(
                tk.END,
                f"Username: {item['username']}\n"
            )

            result_box.insert(
                tk.END,
                f"Password: {decrypted_password}\n"
            )

            found = True

    if not found:
        result_box.insert(
            tk.END,
            "No matching website found.\n"
        )

# =========================
# DELETE PASSWORD
# =========================

def delete_password():

    website = website_entry.get()

    data = load_passwords()

    new_data = []

    deleted = False

    for item in data:

        if item["website"] != website:
            new_data.append(item)

        else:
            deleted = True

    save_passwords(new_data)

    if deleted:
        messagebox.showinfo(
            "Deleted",
            "Password Deleted Successfully"
        )

    else:
        messagebox.showerror(
            "Error",
            "Website Not Found"
        )

# =========================
# RETRIEVE PASSWORD
# =========================

def retrieve_password():

    website = website_entry.get()

    data = load_passwords()

    result_box.delete(1.0, tk.END)

    found = False

    for item in data:

        if item["website"] == website:

            decrypted_password = cipher.decrypt(
                item["password"].encode()
            ).decode()

            result_box.insert(
                tk.END,
                f"Retrieved Password:\n\n"
            )

            result_box.insert(
                tk.END,
                f"Website : {item['website']}\n"
            )

            result_box.insert(
                tk.END,
                f"Username: {item['username']}\n"
            )

            result_box.insert(
                tk.END,
                f"Password: {decrypted_password}\n"
            )

            found = True

    if not found:

        result_box.insert(
            tk.END,
            "Password not found.\n"
        )

# =========================
# PASSWORD GENERATOR
# =========================

def generate_password():

    characters = (
        string.ascii_letters +
        string.digits +
        "!@#$%^&*"
    )

    password = "".join(
        random.choice(characters)
        for i in range(12)
    )

    password_entry.delete(0, tk.END)
    password_entry.insert(0, password)

# =========================
# GUI WINDOW
# =========================

root = tk.Tk()

root.title("Password Manager")
root.geometry("500x600")

# =========================
# LABELS
# =========================

tk.Label(root, text="Website").pack()

website_entry = tk.Entry(root, width=40)
website_entry.pack()

tk.Label(root, text="Username").pack()

username_entry = tk.Entry(root, width=40)
username_entry.pack()

tk.Label(root, text="Password").pack()

password_entry = tk.Entry(root, width=40)
password_entry.pack()

# =========================
# BUTTONS
# =========================

tk.Button(
    root,
    text="Generate Password",
    command=generate_password
).pack(pady=5)

tk.Button(
    root,
    text="Add Password",
    command=add_password
).pack(pady=5)

tk.Button(
    root,
    text="View Passwords",
    command=view_passwords
).pack(pady=5)

tk.Button(
    root,
    text="Search Password",
    command=search_password
).pack(pady=5)

tk.Button(
    root,
    text="Delete Password",
    command=delete_password
).pack(pady=5)

tk.Button(
    root,
    text="Retrieve Password",
    command=retrieve_password
).pack(pady=5)

# =========================
# RESULT BOX
# =========================

result_box = tk.Text(root, width=60, height=20)

result_box.pack(pady=10)

# =========================
# RUN GUI
# =========================

root.mainloop()
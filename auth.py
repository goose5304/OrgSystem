import tkinter as tk
from tkinter import messagebox
import json
import os
from trialpythondatabase import StudentOrgApp

def load_credentials():
    """Load credentials from a text file containing JSON data"""
    try:
        # # check if credentials file exists
        # if not os.path.exists("user.txt"):
        #     # Create default credentials file if it doesn't exist
        #     default_creds = {
        #         "admin": "admin127",
        #         "user1": "password123",
        #         "student": "student456"
        #     }
        #     with open("user.txt", "w") as file:
        #         json.dump(default_creds, file, indent=4)
        #     print("Created default credentials.txt file")
        
        # Load credentials from file
        with open("user.txt", "r") as file:
            credentials = json.load(file)
        return credentials
    
    except json.JSONDecodeError:
        messagebox.showerror("Error", "Invalid format in credentials.txt file")
        return {}
    except Exception as e:
        messagebox.showerror("Error", f"Error reading credentials file: {str(e)}")
        return {}

def authenticate():
    entered_username = username_entry.get()
    entered_password = password_entry.get()
    
    # Load credentials from file
    credentials = load_credentials()
    
    # Check if entered credentials match any in the file
    if entered_username in credentials and credentials[entered_username] == entered_password:
        messagebox.showinfo("Login Success", f"Welcome, {entered_username}!")
        root.destroy()

        app_root = tk.Tk()
        app = StudentOrgApp(app_root)
        app_root.mainloop()
    else:
        messagebox.showerror("Login Failed", "Invalid username or password")

def open_main_app():
    main_app = tk.Tk()
    main_app.title("Main Application")
    main_app.geometry("450x200")
    
    tk.Label(main_app, text="Welcome to the Main Application!").pack(pady=50)
    main_app.mainloop()

# GUI Setup
root = tk.Tk()
root.title("Login")
root.geometry("450x200")

tk.Label(root, text="Username:").pack(pady=5)
username_entry = tk.Entry(root)
username_entry.pack()

tk.Label(root, text="Password:").pack(pady=5)
password_entry = tk.Entry(root, show="*")
password_entry.pack()

tk.Button(root, text="Login", command=authenticate).pack(pady=20)

root.mainloop()
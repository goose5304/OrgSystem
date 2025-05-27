import tkinter as tk 
from tkinter import messagebox 
import json 
import os 
from ADMIN.admin_main import StudentOrgApp 
from MEMBER.user_main import memberPOV
import mariadb 

# GENERATING USER.TXT 
def generate_credentials_file(): 
    # reset 
    if os.path.exists("user.txt"):
        print("Deleting existing user.txt file...")
        os.remove("user.txt")
    
    # connect to db to fetch data
    try: 
        conn = mariadb.connect( 
            user="admin", 
            password="admin", 
            host="127.0.0.1", 
            database="127proj" 
        ) 
        cursor = conn.cursor() 
        print("Database connection successful!")

        # fetch student_id and first name 
        print("Fetching student data...")
        cursor.execute("SELECT student_id, fname FROM member") 
        students = cursor.fetchall() 
        print(f"Found {len(students)} students in database")

        # Initialize credentials dictionary
        credentials = {}
        
        if not students:
            print("No students found in member table. Creating test credentials...")
            # Add some test credentials if needed
            credentials = {
                "202011111": "Dylan",
                "2020-00002": "Student"
            }
        else:
            # Create dictionary of credentials from database
            credentials = {str(student_id): fname for student_id, fname in students} 

        # Write credentials to file
        with open("user.txt", "w", encoding='utf-8') as file: 
            json.dump(credentials, file, indent=4, ensure_ascii=False)
        
        conn.close() 
        print("Credentials file generated successfully!")
        print(f"Available login credentials: {list(credentials.keys())}")

    except mariadb.Error as e: 
        print(f"Database Error: {e}")

# LOADING USER.TXT
def load_credentials(): 
    try: 
        if not os.path.exists("user.txt"):
            print("user.txt does not exist")
            return {}
            
        with open("user.txt", "r", encoding='utf-8') as file: 
            content = file.read().strip()
            
        if not content:
            print("user.txt is empty")
            return {}
            
        # Parse JSON
        credentials = json.loads(content)
        print(f"Successfully loaded {len(credentials)} credentials")
        return credentials 
        
    except Exception as e: 
        print(f"Error loading credentials: {e}")
        return {} 

# AUTHENTICATION
def authenticate(): 
    entered_username = username_entry.get().strip()
    entered_password = password_entry.get().strip()
     
    if not entered_username or not entered_password:
        messagebox.showerror("Login Failed", "Please enter both ID and password")
        return
        
    # Load credentials from file 
    credentials = load_credentials() 
    
    # If no credentials or login fails, automatically reset and try again
    if not credentials:
        print("No credentials found, automatically resetting...")
        reset_credentials()
        credentials = load_credentials()
        
        if not credentials:
            messagebox.showerror("Login Failed", "Could not generate credentials. Please check database connection.")
            return
    
    # for debugging !!
    print(f"Login attempt - ID: {entered_username}")
    print(f"Available student numbers (ID): {list(credentials.keys())}")
    
    # check credentials
    if entered_username in credentials and credentials[entered_username] == entered_password: 
        messagebox.showinfo("Login Success", f"Welcome, {entered_password}!") 
        root.destroy() 

        # subject to change, will be member's POV
        app_root = tk.Tk() 
        app = memberPOV(app_root, username = entered_username) 
        app_root.mainloop() 

    elif entered_username == "admin" and entered_password == "admin127":
        print("ADMIN is logged in")

        messagebox.showinfo("Login Success", f"Welcome back, Admin!") 
        root.destroy() 

        app_root = tk.Tk() 
        app = StudentOrgApp(app_root) 
        app_root.mainloop() 
    else: 
        print("Login failed, attempting credential reset...")
        reset_credentials()
        credentials = load_credentials()
        
        if credentials and entered_username in credentials and credentials[entered_username] == entered_password:
            messagebox.showinfo("Login Success", f"Welcome, {entered_password}!") 
            root.destroy() 
            
            app_root = tk.Tk() 
            app = memberPOV(app_root, username = entered_password) 
            app_root.mainloop()
        else:
            print(f"Login still failed after reset. Available usernames: {list(credentials.keys()) if credentials else 'None'}")
            messagebox.showerror("Login Failed", "Invalid ID or password") 

def reset_credentials():
    try:
        if os.path.exists("user.txt"):
            os.remove("user.txt")
            print("Deleted existing user.txt")
        generate_credentials_file()
        print("Credentials reset completed")
    except Exception as e:
        print(f"Error resetting credentials: {e}")


print("Starting application...")
generate_credentials_file()  

# GUI Setup 
root = tk.Tk() 
root.title("Student Organization DBMS") 
root.geometry("500x350") 

# Title
tk.Label(root, text="Student Login System", font=("Arial", 16, "bold")).pack(pady=15)

# Login form
tk.Label(root, text="ID:", font=("Arial", 10)).pack(pady=5) 
username_entry = tk.Entry(root, width=25, font=("Arial", 10)) 
username_entry.pack(pady=5) 

tk.Label(root, text="Password:", font=("Arial", 10)).pack(pady=5) 
password_entry = tk.Entry(root, show="*", width=25, font=("Arial", 10)) 
password_entry.pack(pady=5) 

# Buttons
tk.Button(root, text="Login", command=authenticate, width=15, height=2, 
          font=("Arial", 10, "bold")).pack(pady=15) 

root.mainloop()
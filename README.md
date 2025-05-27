# CMSC 127 - Project  
## Student Organization Management System

**Members:**  
- Canape, Daphne  
- Esquivel, Yzza Veah  
- Simbulan, Dylan  

**Section:** ST12L  

---

## Description
This is a student organization management system built with Python (Tkinter GUI) and MariaDB for the database backend. It allows organization officers to manage member records, payment tracking, and generate various reports.

---

## Features

### Member Management
- Add, edit, delete member profiles
- Assign roles, committees, and status
- Record academic year, semester, and batch info

### Payments & Dues
- Track payments and outstanding dues
- View payment history per member

### Reports

#### 1. Member Reports
- Filter members by:
  - Organization, Academic Year, Status, Role, Committee
  - Degree Program, Batch
- View Executive Committee members for a specific year
- List all Presidents (or any role) in reverse chronological order

#### 2. Alumni Reports
- View all alumni as of a selected date

#### 3. Active Status Reports
- View percentage of active vs inactive members over the last n semesters

---

## Technologies Used
- Python
- Tkinter (GUI)
- MariaDB (Database)
- SQL (for queries and filters)

---
## Setup Instructions (Local)

1. **Download the Project Files**
   - Copy or move the entire `127-PROJECT` folder to your local machine.

2. **Navigate to the Project Directory**
   Open a terminal and run:
   cd /path/to/127-PROJECT

3. **Create and Activate a Virtual Environment**
   For Linux/macOS:
   python3 -m venv venv  
   source venv/bin/activate

   For Windows:
   python -m venv venv  
   venv\Scripts\activate.bat

4. **Install Dependencies**
   pip install -r mariadb

5. **Configure the Database**
   - Make sure MariaDB is installed and running. (use the root)
   - Open a terminal or command prompt and run:
     mysql -u <username> -p
   - Inside the MariaDB shell:
     CREATE DATABASE 127proj;
   - Then import the SQL schema file:
     mysql -u <username> -p 127proj < schema.sql

6. **Run the Application**
   python main.py

7. **(Optional) Generate Dummy User Credentials**
   python auth.py

8. **Log in as Admin on your first run!**
   - **Username:** `admin`
   - **Password:** `admin127`
---

## Notes
- Ensure your `mariadb` Python connector is installed.
- You can customize the database credentials in `main.py` and `auth.py`.

---

## References
- https://www.youtube.com/watch?v=vusUfPBsggw&t=3033s
- https://www.youtube.com/watch?v=MeMCBdnhvQs&list=PLs3IFJPw3G9IiHm9PEP1UaMtuvACmxVMj
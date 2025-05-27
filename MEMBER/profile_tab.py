from tkinter import ttk

def create_profile_tab(notebook, student_id, fname, minit, lname, suffix, gender, degprog):
    fname = fname if fname is not None else ""
    minit = minit if minit is not None else ""
    lname = lname if lname is not None else ""
    suffix = suffix if suffix is not None else ""
    gender = gender if gender is not None else "Not specified"
    degprog = degprog if degprog is not None else "Not specified"
    
    full_name = f"{fname} {minit} {lname} {suffix}".strip()
    tab = ttk.Frame(notebook)
    notebook.add(tab, text="My Profile")
    
    ttk.Label(tab, text="Student Number", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=20, pady=10, sticky="w")
    ttk.Label(tab, text=student_id, font=("Arial", 12)).grid(row=0, column=1, padx=10, pady=10, sticky="w")

    ttk.Label(tab, text="Full Name:", font=("Arial", 12, "bold")).grid(row=1, column=0, padx=20, pady=10, sticky="w")
    ttk.Label(tab, text=full_name, font=("Arial", 12)).grid(row=1, column=1, padx=10, pady=10, sticky="w")

    ttk.Label(tab, text="Gender:", font=("Arial", 12, "bold")).grid(row=2, column=0, padx=20, pady=10, sticky="w")
    ttk.Label(tab, text=gender, font=("Arial", 12)).grid(row=2, column=1, padx=10, pady=10, sticky="w")

    ttk.Label(tab, text="Degree Program:", font=("Arial", 12, "bold")).grid(row=3, column=0, padx=20, pady=10, sticky="w")
    ttk.Label(tab, text=degprog, font=("Arial", 12)).grid(row=3, column=1, padx=10, pady=10, sticky="w")

    return tab

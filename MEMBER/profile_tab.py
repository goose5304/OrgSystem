from tkinter import ttk, StringVar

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
    
    # Student number visibility toggle
    student_number_var = StringVar(value="●●●●●●●●●")
    is_visible = [False]  # Use a mutable object to toggle inside nested function

    def toggle_visibility():
        if is_visible[0]:
            student_number_var.set("●●●●●●●●●")
            toggle_btn.config(text="Show")
        else:
            student_number_var.set(str(student_id))
            toggle_btn.config(text="Hide")
        is_visible[0] = not is_visible[0]

    # Labels and fields
    ttk.Label(tab, text="Student Number:", font=("Arial", 12, "bold")).grid(row=0, column=0, padx=20, pady=10, sticky="w")
    ttk.Label(tab, textvariable=student_number_var, font=("Arial", 12)).grid(row=0, column=1, padx=10, pady=10, sticky="w")
    toggle_btn = ttk.Button(tab, text="Show", command=toggle_visibility)
    toggle_btn.grid(row=0, column=2, padx=10, pady=10)

    ttk.Label(tab, text="Full Name:", font=("Arial", 12, "bold")).grid(row=1, column=0, padx=20, pady=10, sticky="w")
    ttk.Label(tab, text=full_name, font=("Arial", 12)).grid(row=1, column=1, padx=10, pady=10, sticky="w")

    ttk.Label(tab, text="Gender:", font=("Arial", 12, "bold")).grid(row=2, column=0, padx=20, pady=10, sticky="w")
    ttk.Label(tab, text=gender, font=("Arial", 12)).grid(row=2, column=1, padx=10, pady=10, sticky="w")

    ttk.Label(tab, text="Degree Program:", font=("Arial", 12, "bold")).grid(row=3, column=0, padx=20, pady=10, sticky="w")
    ttk.Label(tab, text=degprog, font=("Arial", 12)).grid(row=3, column=1, padx=10, pady=10, sticky="w")

    return tab

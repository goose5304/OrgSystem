"""
Alumni Reports logic.
"""
def run_alumni_report(cursor, org_id, as_of_date):
    """
    Fetch alumni report rows as of a given date.
    Returns a list of tuples (rows) with the format:
    ['Student ID', 'First Name', 'Middle Initial', 'Last Name', 'Suffix',
     'Gender', 'Graduation Date', 'Organization', 'Academic Year', 'Semester', 'Batch']
    """
    query = '''
        SELECT 
            s.student_id, m.fname, m.minit, m.lname, m.suffix, m.gender, 
            s.graduation_date, o.name, s.ay, s.semester, s.batch
        FROM serves s
        JOIN member m ON s.student_id = m.student_id
        JOIN org o ON s.org_id = o.org_id
        WHERE (s.org_id = ? OR ? = 0)
          AND s.graduation_date <= ?
          AND s.status = 'alumni'
        ORDER BY s.graduation_date DESC;
    '''
    params = [org_id, org_id, as_of_date]
    cursor.execute(query, params)
    return cursor.fetchall()

"""
Alumni Reports logic and SQL queries.
"""
def run_alumni_report(cursor, org_id, as_of_date):
    """
    Fetch alumni report rows as of a given date.
    Returns a list of tuples (rows).
    """
    query = '''
        SELECT s.student_id, m.fname, m.lname, s.ay, s.semester, s.batch, s.graduation_date
          FROM serves s
          JOIN member m ON s.student_id = m.student_id
         WHERE (s.org_id = ? OR ? = 0)
           AND s.graduation_date <= ?
           AND s.status = 'alumni'
        ORDER BY s.graduation_date DESC;
    '''
    params = [org_id, org_id, as_of_date]
    cursor.execute(query, params)
    return cursor.fetchall() 
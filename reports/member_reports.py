"""
Member Reports logic and SQL queries.
"""

def run_member_report(cursor, org_id, acad_year, status, role_type, committee, degprog, batch, sort_order):
    """
    Fetch member report rows based on filters.
    Returns a list of tuples (rows).
    """
    query = '''
        SELECT s.student_id, m.fname, m.lname, s.role, s.status,
               s.committee, m.gender, m.degprog, s.batch, s.ay, s.semester
          FROM serves s
          JOIN member m ON s.student_id = m.student_id
         WHERE
           (s.org_id = ? OR ? = 0)
           AND (s.ay = ? OR ? = '')
           AND (s.status = ? OR ? = '')
           AND (CASE WHEN ? = 'Executive' THEN s.role != 'Member'
                     WHEN ? = 'Member'    THEN s.role = 'Member'
                     ELSE 1 END)
           AND (s.committee = ? OR ? = '')
           AND (m.degprog = ? OR ? = '')
           AND (s.batch = ? OR ? = 0)
        ORDER BY
          CASE WHEN ? = 'desc' THEN s.ay END DESC,
          CASE WHEN ? = 'desc' THEN s.semester END DESC,
          CASE WHEN ? = 'asc'  THEN s.ay END ASC,
          CASE WHEN ? = 'asc'  THEN s.semester END ASC;
    '''
    params = [org_id, org_id, acad_year, acad_year, status, status, role_type, role_type, committee, committee, degprog, degprog, batch, batch, sort_order, sort_order, sort_order, sort_order]
    cursor.execute(query, params)
    return cursor.fetchall() 
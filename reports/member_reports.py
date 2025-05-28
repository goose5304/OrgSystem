# reports/member_reports.py

"""
Member Reports logic.
"""
def run_member_report(cursor,
                      org_id: int,
                      acad_year: str,
                      status: str,
                      role_type: str,
                      committee: str,
                      degprog: str,
                      batch: int,
                      gender: str,         # added gender param
                      sort_order: str):

    base_query = """
        SELECT
            m.student_id,
            m.fname,
            m.minit,
            m.lname,
            m.suffix,
            m.gender,
            m.degprog,
            s.role,
            s.status,
            s.committee,
            s.batch,
            s.ay,
            s.semester
        FROM serves s
        JOIN member m ON s.student_id = m.student_id
        WHERE 1=1
    """
    params = []

    if org_id != 0:
        base_query += " AND s.org_id = ?"
        params.append(org_id)

    if acad_year:
        base_query += " AND s.ay = ?"
        params.append(acad_year)

    if status:
        base_query += " AND s.status = ?"
        params.append(status)

    if role_type == "Executive":
        base_query += " AND s.role <> 'Member'"
    elif role_type == "Member":
        base_query += " AND s.role = 'Member'"

    if committee:
        base_query += " AND s.committee = ?"
        params.append(committee)

    if degprog:
        base_query += " AND m.degprog = ?"
        params.append(degprog)

    if batch:
        base_query += " AND s.batch = ?"
        params.append(batch)

    if gender:
        base_query += " AND m.gender = ?"
        params.append(gender)

    base_query += f" ORDER BY s.ay {sort_order.upper()}, s.semester {sort_order.upper()}"

    cursor.execute(base_query, params)
    return cursor.fetchall()

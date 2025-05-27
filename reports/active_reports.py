"""
Active Reports logic and SQL queries.
"""
def run_active_report(cursor, org_id, n_semesters):
    """
    Fetch active vs inactive counts for the latest n semesters for an org.
    Returns a list of tuples [('active', count_active), ('inactive', count_inactive)].
    """
    # Step 1: Get the latest n semesters
    sem_query = '''
        SELECT DISTINCT ay, semester
          FROM serves
         WHERE org_id = ?
         ORDER BY ay DESC, semester DESC
         LIMIT ?
    '''
    cursor.execute(sem_query, (org_id, n_semesters))
    sems = cursor.fetchall()
    if not sems:
        return []
    # Step 2: Count active/inactive in those semesters
    placeholders = ','.join(['(?, ?)'] * len(sems))
    flat_sems = [item for tup in sems for item in tup]
    count_query = f'''
        SELECT s.status, COUNT(*)
          FROM serves s
         WHERE s.org_id = ?
           AND (s.ay, s.semester) IN ({placeholders})
         GROUP BY s.status
    '''
    params = [org_id] + flat_sems
    cursor.execute(count_query, params)
    return cursor.fetchall() 
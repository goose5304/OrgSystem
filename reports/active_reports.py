"""
Active Reports logic.
"""

def run_active_report(cursor, org_ids, n_semesters):
    """
    Fetch the percentage of active vs inactive members for each organization
    over the last n_semesters.
    org_ids: list of org_id ints (empty list → no orgs)
    Returns a list of tuples: (org_name, active_count, total_count, percent_active)
    """
    results = []
    for org_id in org_ids:
        # 1) get last n semesters
        cursor.execute('''
            SELECT DISTINCT ay, semester
              FROM serves
             WHERE org_id = ?
             ORDER BY ay DESC, semester DESC
             LIMIT ?
        ''', (org_id, n_semesters))
        sems = cursor.fetchall()
        if not sems:
            continue

        # build placeholders for tuple IN
        placeholders = ','.join(['(?, ?)'] * len(sems))
        flat = [item for pair in sems for item in pair]

        # 2) count active/inactive in those terms
        query = f'''
            SELECT status, COUNT(*)
              FROM serves
             WHERE org_id = ?
               AND (ay, semester) IN ({placeholders})
               AND status IN ('active','inactive')
             GROUP BY status
        '''
        params = [org_id] + flat
        cursor.execute(query, params)
        counts = dict(cursor.fetchall())

        total = counts.get('active', 0) + counts.get('inactive', 0)
        if total == 0:
            continue

        active = counts.get('active', 0)
        pct = round((active/total)*100, 2)

        # fetch org name
        cursor.execute("SELECT name FROM org WHERE org_id = ?", (org_id,))
        row = cursor.fetchone()
        name = row[0] if row else f"Org {org_id}"

        results.append((name, active, total, pct))

    return results

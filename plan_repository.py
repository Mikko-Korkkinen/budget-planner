import db

def delete_plan_from_db(plan_id, access_code):
    db.execute("DELETE FROM comments WHERE bplan_id = ?", [plan_id])
    db.execute("DELETE FROM expenses WHERE bplan_id = ?", [plan_id])
    db.execute("DELETE FROM accesses WHERE access_code = ?", [access_code])
    db.execute("DELETE FROM bplan WHERE id = ?", [plan_id])
import db

def delete_plan_from_db(plan_id, access_code):
    db.execute("DELETE FROM comments WHERE bplan_id = ?", [plan_id])
    db.execute("DELETE FROM expenses WHERE bplan_id = ?", [plan_id])
    db.execute("DELETE FROM accesses WHERE access_code = ?", [access_code])
    db.execute("DELETE FROM bplan WHERE id = ?", [plan_id])

def code_not_in_db(code):
    if db.query("SELECT * FROM bplan WHERE access_code = ?", [code]) == []:
        return True
    return False

def get_password_hash(username):
    return db.query("SELECT password_hash FROM users WHERE username = ?", [username])

def get_expenses(plan_id):
    return db.query(
        """
        SELECT expense_title, expense_amount 
        FROM expenses 
        WHERE bplan_id = ?
        """,
        [plan_id],
    )

def get_plans(username, title, selected, limit=-1, offset=-1):
    sql = """
        SELECT p.id, p.title, p.classification, p.budget, p.access_code
        FROM bplan p JOIN users u ON u.id = p.owner_id
        WHERE u.username = ?
    """
    params = [username]

    if title:
        sql += " AND p.title LIKE ?"
        params.append("%" + title + "%")

    sql += " AND p.classification IN (" + ",".join("?" * len(selected)) + ")"
    params += selected

    sql += " ORDER BY p.title, p.id LIMIT ? OFFSET ?"
    params += [limit, offset]

    return db.query(sql, params)

def get_shared_plans(username, title, selected, limit=-1, offset=-1):
    sql = """
        SELECT p.id, p.title, p.classification, p.budget, o.username AS owner
        FROM accesses a
        JOIN bplan p ON p.access_code = a.access_code
        JOIN users o ON o.id = p.owner_id
        JOIN users me ON me.id = a.user_id
        WHERE me.username = ?
    """
    params = [username]

    if title:
        sql += " AND p.title LIKE ?"
        params.append("%" + title + "%")

    sql += " AND p.classification IN (" + ",".join("?" * len(selected)) + ")"
    params += selected

    sql += " ORDER BY p.title, p.id LIMIT ? OFFSET ?"
    params += [limit, offset]

    return db.query(sql, params)

def username_not_avaivable(username):
    if db.query("SELECT * FROM users WHERE username = ?", [username]) == []:
        return False
    return True

def add_user_to_db(username, password_hash):
    db.execute(
        """
        INSERT INTO users (username, password_hash) 
        VALUES (?, ?)
        """,
        [username, password_hash],
    )

def get_owner_id(username):
    return db.query("SELECT id FROM users WHERE username = ?", [username])

def add_plan_to_db(title, owner_id, budget, classification, access_code):
    db.execute(
        """
        INSERT INTO bplan (title, owner_id, budget, classification, access_code)
        VALUES (?, ?, ?, ?, ?)
        """,
        [title, owner_id[0]["id"], budget, classification, access_code],
    )
    return db.last_insert_id()

def add_expense(plan_id, description, amount):
    db.execute(
        """
        INSERT INTO expenses (bplan_id, expense_title, expense_amount)
        VALUES (?, ?, ?)
        """,
        [plan_id, description, amount],
    )

def get_access_code(plan_id, username):
    return db.query(
        """
        SELECT bplan.access_code
        FROM bplan JOIN users ON users.id = bplan.owner_id
        WHERE bplan.id = ? AND users.username = ?
        """,
        [plan_id, username],
    )

def get_plan(plan_id, username):
    return db.query(
        """
        SELECT bplan.id, bplan.title, bplan.classification, bplan.budget
        FROM bplan JOIN users ON users.id = bplan.owner_id
        WHERE bplan.id = ? AND users.username = ?
        """,
        [plan_id, username],
    )

def update_plan(title, budget, classification, plan_id, new_expenses):
    db.execute(
        "UPDATE bplan SET title = ?, budget = ?, classification = ? WHERE id = ?",
        [title, budget, classification, plan_id],
    )

    db.execute("DELETE FROM expenses WHERE bplan_id = ?", [plan_id])
    for description, amount in new_expenses:
        db.execute(
            "INSERT INTO expenses (bplan_id, expense_title, expense_amount) VALUES (?, ?, ?)",
            [plan_id, description, amount],
        )

def get_user_id(username):
    return db.query("SELECT id FROM users WHERE username = ?", [username],)[0]["id"]

def user_trying_to_access_their_own_plan(user_id, access_code):
    if db.query(
        """
        SELECT * 
        FROM bplan 
        WHERE owner_id = ? AND access_code = ?
        """,
        [user_id, access_code],
    ) == []:
        return False
    return True

def user_already_has_access(user_id, access_code):
    if db.query(
        """
        SELECT * 
        FROM accesses 
        WHERE user_id = ? AND access_code = ?
        """,
        [user_id, access_code],
    ) == []:
        return False
    return True

def unvalid_code(access_code):
    if db.query("SELECT * FROM bplan WHERE access_code = ?", [access_code],) == []:
        return True
    return False

def grant_access(user_id, access_code):
    db.execute("INSERT INTO accesses (user_id, access_code) VALUES (?, ?)", [user_id, access_code],)

def get_accessable_plan(plan_id, user_id):
    return db.query(
        """
        SELECT id, title, classification, budget, owner_id
        FROM bplan
        WHERE id = ? AND (
            owner_id = ? OR access_code IN (
                SELECT access_code FROM accesses WHERE user_id = ?
            )
        )
        """,
        [plan_id, user_id, user_id],
    )

def add_comment_to_db(plan_id, user_id, text):
    db.execute(
        """
        INSERT INTO comments (bplan_id, user_id, comment)
        VALUES (?, ?, ?)
        """,
        [plan_id, user_id, text],
    )

def get_comments(plan_id):
    return db.query(
        """
        SELECT comments.id, users.username, comments.comment, comments.created_at
        FROM comments JOIN users ON users.id = comments.user_id
        WHERE comments.bplan_id = ?
        ORDER BY comments.id
        """,
        [plan_id],
    )

def get_comment(comment_id):
    return db.query(
        """
        SELECT comments.bplan_id, comments.user_id, bplan.owner_id
        FROM comments JOIN bplan ON bplan.id = comments.bplan_id
        WHERE comments.id = ?
        """,
        [comment_id],
    )

def delete_comment_from_db(comment_id):
    db.execute("DELETE FROM comments WHERE id = ?", [comment_id])

def remove_access_from_db(plan_id, username):
    access_code = db.query(
        """
        SELECT access_code
        FROM bplan
        WHERE id = ?
        """,
        [plan_id],
    )[0]["access_code"]

    user_id = get_user_id(username)
    db.execute("DELETE FROM accesses WHERE access_code = ? AND user_id = ?", [access_code, user_id])

def count_plans(username, title, selected):
    sql = """
        SELECT COUNT(*) AS n
        FROM bplan p JOIN users u ON u.id = p.owner_id
        WHERE u.username = ?
    """
    params = [username]

    if title:
        sql += " AND p.title LIKE ?"
        params.append("%" + title + "%")

    sql += " AND p.classification IN (" + ",".join("?" * len(selected)) + ")"
    params += selected

    return db.query(sql, params)[0]["n"]

def count_shared_plans(username, title, selected):
    sql = """
        SELECT COUNT(*) AS n
        FROM accesses a
        JOIN bplan p ON p.access_code = a.access_code
        JOIN users me ON me.id = a.user_id
        WHERE me.username = ?
    """
    params = [username]

    if title:
        sql += " AND p.title LIKE ?"
        params.append("%" + title + "%")

    sql += " AND p.classification IN (" + ",".join("?" * len(selected)) + ")"
    params += selected

    return db.query(sql, params)[0]["n"]

def get_budget_total(username):
    return db.query(
        """
        SELECT COALESCE(SUM(p.budget), 0) AS n
        FROM bplan p JOIN users u ON u.id = p.owner_id
        WHERE u.username = ?
        """,
        [username],
    )[0]["n"]

def get_shared_budget_total(username):
    return db.query(
        """
        SELECT COALESCE(SUM(p.budget), 0) AS n
        FROM accesses a
        JOIN bplan p ON p.access_code = a.access_code
        JOIN users me ON me.id = a.user_id
        WHERE me.username = ?
        """,
        [username],
    )[0]["n"]

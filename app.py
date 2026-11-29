import sqlite3
from flask import Flask, abort
from flask import request, session, redirect, render_template
from werkzeug.security import generate_password_hash, check_password_hash
import db
import config
import secrets
from plan_repository import delete_plan_from_db

app = Flask(__name__)
app.secret_key = config.secret_key

LABELS = {"A": "Personal", "B": "Household", "C": "Business", "D": "Other"}
default_classes = list(LABELS)
MAX_EXPENSES = 10
code_len = 3

def parse_expenses(descriptions, amounts):
    if len(descriptions) > MAX_EXPENSES or len(descriptions) != len(amounts):
        return None, "Invalid expenses."

    expenses = []
    for description, amount_text in zip(descriptions, amounts):
        description = description.strip()
        amount_text = amount_text.strip()

        if not description and not amount_text:
            continue

        try:
            amount = int(amount_text)
        except ValueError:
            return None, "Each expense needs a description and a whole-number amount."
        if not description or amount < 0:
            return None, "Each expense needs a description and a non-negative amount."

        expenses.append((description, amount))

    if not expenses:
        return None, "Add at least one expense."
    return expenses, None

def new_code():
    while True:
        code = secrets.token_hex(code_len)
        rows = db.query("SELECT * FROM bplan WHERE access_code = ?", [code])

        if rows == []:
            return code


@app.route("/", methods=["GET", "POST"])
def index():
    error = None
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]
        rows = db.query("SELECT password_hash FROM users WHERE username = ?", [username])
        if rows and check_password_hash(rows[0]["password_hash"], password):
            session["username"] = username
            return redirect("/")
        error = "Wrong username or password"

    username = session.get("username")
    plans = []
    shared_plans = []
    title = ""
    selected = default_classes

    if username:
        title = request.args.get("title", "").strip()

        if "searched" in request.args:
            selected = [c for c in request.args.getlist("classification") if c in default_classes]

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

        sql += " ORDER BY p.title"
        rows = db.query(sql, params)

        plans = []
        for row in rows:
            expenses = db.query(
                "SELECT expense_title, expense_amount FROM expenses WHERE bplan_id = ?",
                [row["id"]],
            )
            plans.append({
                "id": row["id"],
                "title": row["title"],
                "classification": row["classification"],
                "budget": row["budget"],
                "access_code": row["access_code"],
                "expenses": expenses,
                "total": sum(e["expense_amount"] for e in expenses),
            })

        shared_sql = """
            SELECT p.id, p.title, p.classification, p.budget, o.username AS owner
            FROM accesses a
            JOIN bplan p ON p.access_code = a.access_code
            JOIN users o ON o.id = p.owner_id
            JOIN users me ON me.id = a.user_id
            WHERE me.username = ?
        """
        shared_params = [username]

        if title:
            shared_sql += " AND p.title LIKE ?"
            shared_params.append("%" + title + "%")

        shared_sql += " AND p.classification IN (" + ",".join("?" * len(selected)) + ")"
        shared_params += selected
        shared_sql += " ORDER BY p.title"

        for row in db.query(shared_sql, shared_params):
            expenses = db.query(
                "SELECT expense_title, expense_amount FROM expenses WHERE bplan_id = ?",
                [row["id"]],
            )
            shared_plans.append({
                "id": row["id"],
                "title": row["title"],
                "classification": row["classification"],
                "budget": row["budget"],
                "owner": row["owner"],
                "expenses": expenses,
                "total": sum(e["expense_amount"] for e in expenses),
            })

    return render_template("index.html", username=username, error=error, plans=plans, shared_plans=shared_plans, title=title, selected=selected, labels=LABELS)

@app.route("/register", methods=["GET", "POST"])
def register():
    error = None
    if request.method == "POST":
        username = request.form["username"].strip()
        password1 = request.form["password1"]
        password2 = request.form["password2"]

        if " " in username:
            error = "Username can not contain any spaces."

        elif password1 != password2:
            error = "Passwords don't match."

        elif " " in password1:
            error = "Password can not contain any spaces."

        elif len(password1) < 8:
            error = "Password must be at least 8 characters."

        elif len(password1) > 128:
            error = "Password is too long."

        else:        
            try:
                db.execute(
                    "INSERT INTO users (username, password_hash) VALUES (?, ?)",
                    [username, generate_password_hash(password1)],
                )
                session["username"] = username

                return redirect("/")

            except sqlite3.IntegrityError:
                error = "Username not available."

    return render_template("register.html", error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/create", methods=["GET", "POST"])
def create():
    if "username" not in session:
        return redirect("/")

    error = None
    if request.method == "POST":
        title = request.form["title"].strip()
        classification = request.form["classification"]

        try:
            budget = int(request.form["budget"])
        except ValueError:
            budget = None

        expenses, expense_error = parse_expenses(
            request.form.getlist("expense_description"),
            request.form.getlist("expense_amount"),
        )


        if not title:
            error = "Title is required."

        elif budget is None or budget < 0:
            error = "Budget must be a whole number and can't be negative."

        elif classification not in default_classes:
            error = "Choose a classification"

        elif expense_error:
            error = expense_error

        else:
            access_code = new_code()
            owner = db.query("SELECT id FROM users WHERE username = ?", [session["username"]])
            db.execute("INSERT INTO bplan (title, owner_id, budget, classification, access_code) VALUES (?, ?, ?, ?, ?)", [title, owner[0]["id"], budget, classification, access_code],)

            plan_id = db.last_insert_id()
            for description, amount in expenses:
                db.execute(
                    "INSERT INTO expenses (bplan_id, expense_title, expense_amount) VALUES (?, ?, ?)",
                    [plan_id, description, amount],
                )
            return redirect("/")

    return render_template("create.html", error=error, labels=LABELS, max_expenses=MAX_EXPENSES)

@app.route("/delete_plan/<int:plan_id>", methods=["POST"])
def delete_plan(plan_id):
    if "username" not in session:
        abort(403)

    rows = db.query(
        """
        SELECT bplan.access_code
        FROM bplan JOIN users ON users.id = bplan.owner_id
        WHERE bplan.id = ? AND users.username = ?
        """,
        [plan_id, session["username"]],
    )
    if not rows:
        abort(403)

    delete_plan_from_db(plan_id, rows[0]["access_code"])
    return redirect("/")

@app.route("/edit_plan/<int:plan_id>", methods=["GET", "POST"])
def edit_plan(plan_id):
    if "username" not in session:
        return redirect("/")

    rows = db.query(
        """
        SELECT bplan.id, bplan.title, bplan.classification, bplan.budget
        FROM bplan JOIN users ON users.id = bplan.owner_id
        WHERE bplan.id = ? AND users.username = ?
        """,
        [plan_id, session["username"]],
    )
    if not rows:
        abort(403)
    plan = rows[0]

    expenses = db.query(
        "SELECT expense_title, expense_amount FROM expenses WHERE bplan_id = ?",
        [plan_id],
    )

    error = None
    if request.method == "POST":
        title = request.form["title"].strip()
        classification = request.form["classification"]

        try:
            budget = int(request.form["budget"])
        except ValueError:
            budget = None

        new_expenses, expense_error = parse_expenses(
            request.form.getlist("expense_description"),
            request.form.getlist("expense_amount"),
        )

        if not title:
            error = "Title is required."
        elif budget is None or budget < 0:
            error = "Budget must be a whole number and can't be negative."
        elif classification not in default_classes:
            error = "Choose a classification"
        elif expense_error:
            error = expense_error
        else:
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
            return redirect("/")

    return render_template("edit.html", plan=plan, expenses=expenses, error=error, labels=LABELS, max_expenses=MAX_EXPENSES,)

@app.route("/access", methods=["GET", "POST"])
def access():
    if "username" not in session:
        return redirect("/")

    if request.method == "GET":
        return render_template("access.html", error=None)

    error = None

    access_code = request.form["access_code"]

    user_id = db.query(
            """
            SELECT id
            FROM users
            WHERE username = ?
            """,
            [session["username"]],
        )[0]["id"]

    if " " in access_code:
        error = "Code can not contain any spaces."

    elif len(access_code) != code_len * 2:
        error = f"Code has to contain exactly {code_len*2} characters."

    elif db.query(
        """
        SELECT *
        FROM bplan 
        WHERE owner_id = ? AND access_code = ?
        """,
        [user_id, access_code],
    ):
        error = "This plan belongs to you."

    elif db.query(
        """
        SELECT *
        FROM accesses
        WHERE user_id = ? AND access_code = ?
        """,
        [user_id, access_code],
    ):
        error = "You already have an access to this plan."

    elif not db.query(
        """
        SELECT *
        FROM bplan
        WHERE access_code = ?
        """,
        [access_code],
    ):
        error = "Provided code doesn't belong to an existing plan."

    if error:
        return render_template("access.html", error=error)

    db.execute(
        "INSERT INTO accesses (user_id, access_code) VALUES (?, ?)",
        [user_id, access_code],
    )

    return redirect("/")

@app.route("/comment/<int:plan_id>", methods=["GET", "POST"])
def comment(plan_id):
    if "username" not in session:
        return redirect("/")

    user_id = db.query(
        "SELECT id FROM users WHERE username = ?", [session["username"]]
    )[0]["id"]

    rows = db.query(
        """
        SELECT id, title, classification, budget
        FROM bplan
        WHERE id = ? AND (
            owner_id = ? OR access_code IN (
                SELECT access_code FROM accesses WHERE user_id = ?
            )
        )
        """,
        [plan_id, user_id, user_id],
    )
    if not rows:
        abort(403)

    expenses = db.query(
        "SELECT expense_title, expense_amount FROM expenses WHERE bplan_id = ?",
        [plan_id],
    )
    plan = {
        "id": rows[0]["id"],
        "title": rows[0]["title"],
        "classification": rows[0]["classification"],
        "budget": rows[0]["budget"],
        "expenses": expenses,
        "total": sum(e["expense_amount"] for e in expenses),
    }

    error = None
    if request.method == "POST":
        text = request.form["comment"].strip()
        if not text:
            error = "Comment can't be empty."
        elif len(text) > 1000:
            error = "Comment is too long."
        else:
            db.execute(
                "INSERT INTO comments (bplan_id, user_id, comment) VALUES (?, ?, ?)",
                [plan_id, user_id, text],
            )
            return redirect(f"/view_comments/{plan_id}")

    return render_template("comment.html", plan=plan, error=error, labels=LABELS)

@app.route("/view_comments/<int:plan_id>")
def view_comments(plan_id):
    if "username" not in session:
        return redirect("/")

    user_id = db.query(
        "SELECT id FROM users WHERE username = ?", [session["username"]]
    )[0]["id"]

    rows = db.query(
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
    if not rows:
        abort(403)

    expenses = db.query(
        "SELECT expense_title, expense_amount FROM expenses WHERE bplan_id = ?",
        [plan_id],
    )
    plan = {
        "id": rows[0]["id"],
        "title": rows[0]["title"],
        "classification": rows[0]["classification"],
        "budget": rows[0]["budget"],
        "expenses": expenses,
        "total": sum(e["expense_amount"] for e in expenses),
    }

    comments = db.query(
        """
        SELECT comments.id, users.username, comments.comment, comments.created_at
        FROM comments JOIN users ON users.id = comments.user_id
        WHERE comments.bplan_id = ?
        ORDER BY comments.id
        """,
        [plan_id],
    )

    return render_template("view_comments.html", plan=plan, comments=comments, labels=LABELS, username=session["username"], is_owner=rows[0]["owner_id"] == user_id,)

@app.route("/delete_comment/<int:comment_id>", methods=["POST"])
def delete_comment(comment_id):
    if "username" not in session:
        abort(403)

    user_id = db.query(
        "SELECT id FROM users WHERE username = ?", [session["username"]]
    )[0]["id"]

    rows = db.query(
        """
        SELECT comments.bplan_id, comments.user_id, bplan.owner_id
        FROM comments JOIN bplan ON bplan.id = comments.bplan_id
        WHERE comments.id = ?
        """,
        [comment_id],
    )
    if not rows:
        abort(404)

    comment = rows[0]
    if user_id != comment["user_id"] and user_id != comment["owner_id"]:
        abort(403)

    db.execute("DELETE FROM comments WHERE id = ?", [comment_id])
    return redirect(f"/view_comments/{comment['bplan_id']}")
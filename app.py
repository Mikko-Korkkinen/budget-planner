import secrets
import time
import math
from flask import Flask, abort, g
from flask import request, session, redirect, render_template
from werkzeug.security import generate_password_hash, check_password_hash
import config
from plan_repository import (delete_plan_from_db, code_not_in_db, get_password_hash,
                             get_expenses, get_plans, get_shared_plans,
                             username_not_avaivable, add_user_to_db, get_owner_id,
                             add_plan_to_db, add_expense, get_access_code,
                             get_plan, update_plan, get_user_id,
                             user_trying_to_access_their_own_plan,
                             user_already_has_access, unvalid_code, grant_access,
                             get_accessable_plan, add_comment_to_db, get_comments,
                             get_comment, delete_comment_from_db, remove_access_from_db,
                             count_plans, count_shared_plans)

app = Flask(__name__)
app.secret_key = config.secret_key

LABELS = {"A": "Personal", "B": "Household", "C": "Business", "D": "Other"}
default_classes = list(LABELS)
MAX_EXPENSES = 10
MAX_EXPENSE_LEN = 75
CODE_LEN = 3
PAGE_SIZE = 6

def require_login():
    if "user_id" not in session:
        abort(403)

def check_csrf():
    if request.form["csrf_token"] != session["csrf_token"]:
        abort(403)

def parse_expenses(descriptions, amounts):
    if len(descriptions) > MAX_EXPENSES or len(descriptions) != len(amounts):
        return None, "Invalid expenses."

    expense_error = None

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
        if len(description) > MAX_EXPENSE_LEN:
            return None, f"Descriptions of expenses must contain 0-{MAX_EXPENSE_LEN} characters."

        expenses.append((description, amount))

    if not expenses:
        return None, "Add at least one expense."
    return expenses, expense_error

def new_code():
    while True:
        code = secrets.token_hex(CODE_LEN)
        if code_not_in_db(code):
            return code

@app.before_request
def before_request():
    g.start_time = time.time()

@app.after_request
def after_request(response):
    elapsed_time = round(time.time() - g.start_time, 2)
    print("elapsed time:", elapsed_time, "s")
    return response

@app.route("/", methods=["GET", "POST"])
@app.route("/<int:page>/<int:shared_page>")
def index(page=1, shared_page=1):
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)

    error = None
    if request.method == "POST":
        check_csrf()
        username = request.form["username"]
        password = request.form["password"]
        rows = get_password_hash(username)
        if rows and check_password_hash(rows[0]["password_hash"], password):
            session["username"] = username
            session["user_id"] = get_user_id(username)
            return redirect("/")
        error = "Wrong username or password"

    username = session.get("username")
    plans = []
    shared_plans = []
    title = ""
    selected = default_classes
    page_count = 1
    shared_page_count = 1

    if username:
        require_login()
        title = request.args.get("title", "").strip()

        if "searched" in request.args:
            selected = [c for c in request.args.getlist("classification") if c in default_classes]

        page_count = max(math.ceil(count_plans(username, title, selected) / PAGE_SIZE), 1)
        shared_page_count = max(
            math.ceil(count_shared_plans(username, title, selected) / PAGE_SIZE), 1
        )
        page = min(max(page, 1), page_count)
        shared_page = min(max(shared_page, 1), shared_page_count)


        rows = get_plans(username, title, selected, PAGE_SIZE, (page - 1) * PAGE_SIZE)
        for row in rows:
            plan_id = row["id"]
            expenses = get_expenses(plan_id)
            plans.append({
                "id": row["id"],
                "title": row["title"],
                "classification": row["classification"],
                "budget": row["budget"],
                "access_code": row["access_code"],
                "expenses": expenses,
                "total": sum(e["expense_amount"] for e in expenses),
            })

        rows = get_shared_plans(username, title, selected, PAGE_SIZE, (shared_page - 1) * PAGE_SIZE)

        for row in rows:
            plan_id = row["id"]
            expenses = get_expenses(plan_id)
            shared_plans.append({
                "id": row["id"],
                "title": row["title"],
                "classification": row["classification"],
                "budget": row["budget"],
                "owner": row["owner"],
                "expenses": expenses,
                "total": sum(e["expense_amount"] for e in expenses),
            })

    return render_template("index.html", username=username, error=error,
                            plans=plans, shared_plans=shared_plans, title=title,
                            selected=selected, labels=LABELS, page=page,
                            page_count=page_count, shared_page=shared_page,
                            shared_page_count=shared_page_count,
    )

@app.route("/register", methods=["GET", "POST"])
def register():
    if "csrf_token" not in session:
        session["csrf_token"] = secrets.token_hex(16)
    error = None
    if request.method == "POST":
        check_csrf()
        username = request.form["username"].strip()
        password1 = request.form["password1"]
        password2 = request.form["password2"]

        if " " in username:
            error = "Username can not contain any spaces."

        elif username == "":
            error = "Username must contain atleast one character."

        elif password1 != password2:
            error = "Passwords don't match."

        elif " " in password1:
            error = "Password can not contain any spaces."

        elif len(password1) < 8:
            error = "Password must be at least 8 characters."

        elif len(password1) > 128:
            error = "Password is too long."

        else:
            password_hash = generate_password_hash(password1)
            if username_not_avaivable(username):
                error = "Username not avaivable."

            else:
                add_user_to_db(username, password_hash)
                session["username"] = username
                session["user_id"] = get_user_id(username)
                return redirect("/")

    return render_template("register.html", error=error)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/create", methods=["GET", "POST"])
def create():
    require_login()

    error = None
    if request.method == "POST":
        check_csrf()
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
            error = f"Descriptions for expenses must contain 0-{MAX_EXPENSE_LEN} characters."

        else:
            access_code = new_code()
            owner_id = get_owner_id(session["username"])

            plan_id = add_plan_to_db(title, owner_id, budget, classification, access_code)
            for description, amount in expenses:
                add_expense(plan_id, description, amount)
            return redirect("/")

    return render_template("create.html", error=error, labels=LABELS, max_expenses=MAX_EXPENSES)

@app.route("/delete_plan/<int:plan_id>", methods=["POST"])
def delete_plan(plan_id):
    require_login()
    check_csrf()

    access_code = get_access_code(plan_id, session["username"])
    if not access_code:
        abort(403)

    delete_plan_from_db(plan_id, access_code[0]["access_code"])
    return redirect("/")

@app.route("/edit_plan/<int:plan_id>", methods=["GET", "POST"])
def edit_plan(plan_id):
    require_login()

    rows = get_plan(plan_id, session["username"])
    if not rows:
        abort(403)
    plan = rows[0]

    expenses = get_expenses(plan_id)

    error = None
    if request.method == "POST":
        check_csrf()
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
            update_plan(title, budget, classification, plan_id, new_expenses)
            return redirect("/")

    return render_template("edit.html", plan=plan, expenses=expenses,
                            error=error, labels=LABELS, max_expenses=MAX_EXPENSES)

@app.route("/access", methods=["GET", "POST"])
def access():
    require_login()

    if request.method == "GET":
        return render_template("access.html", error=None)

    check_csrf()

    error = None

    access_code = request.form["access_code"]

    user_id = get_user_id(session["username"])

    if " " in access_code:
        error = "Code can not contain any spaces."

    elif len(access_code) != CODE_LEN * 2:
        error = f"Code has to contain exactly {CODE_LEN*2} characters."

    elif user_trying_to_access_their_own_plan(user_id, access_code):
        error = "This plan belongs to you."

    elif user_already_has_access(user_id, access_code):
        error = "You already have an access to this plan."

    elif unvalid_code(access_code):
        error = "Provided code doesn't belong to an existing plan."

    if error:
        return render_template("access.html", error=error)

    grant_access(user_id, access_code)

    return redirect("/")

@app.route("/comment/<int:plan_id>", methods=["GET", "POST"])
def add_comment(plan_id):
    require_login()

    user_id = get_user_id(session["username"])

    rows = get_accessable_plan(plan_id, user_id)
    if not rows:
        abort(403)

    expenses = get_expenses(plan_id)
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
        check_csrf()
        text = request.form["comment"].strip()
        if not text:
            error = "Comment can't be empty."
        elif len(text) > 1000:
            error = "Comment is too long."
        else:
            add_comment_to_db(plan_id, user_id, text)
            return redirect(f"/view_comments/{plan_id}")

    return render_template("comment.html", plan=plan, error=error, labels=LABELS)

@app.route("/view_comments/<int:plan_id>")
def view_comments(plan_id):
    require_login()

    user_id = get_user_id(session["username"])

    rows = get_accessable_plan(plan_id, user_id)
    if not rows:
        abort(403)

    expenses = get_expenses(plan_id)
    plan = {
        "id": rows[0]["id"],
        "title": rows[0]["title"],
        "classification": rows[0]["classification"],
        "budget": rows[0]["budget"],
        "expenses": expenses,
        "total": sum(e["expense_amount"] for e in expenses),
    }

    comments = get_comments(plan_id)

    return render_template("view_comments.html", plan=plan, comments=comments,
                            labels=LABELS, username=session["username"],
                            is_owner=rows[0]["owner_id"] == user_id,)

@app.route("/delete_comment/<int:comment_id>", methods=["POST"])
def delete_comment(comment_id):
    require_login()
    check_csrf()

    user_id = get_user_id(session["username"])

    rows = get_comment(comment_id)
    if not rows:
        abort(404)

    comment = rows[0]

    if user_id not in (comment["user_id", comment["owner_id"]]):
        abort(403)

    delete_comment_from_db(comment_id)
    return redirect(f"/view_comments/{comment['bplan_id']}")

@app.route("/profile", methods=["GET"])
def profile():
    require_login()

    username = session.get("username")
    plans = []
    shared_plans = []
    title = ""
    selected = default_classes
    total_own_budget = 0
    total_shared_budget = 0

    if username:
        title = request.args.get("title", "").strip()

        if "searched" in request.args:
            selected = [c for c in request.args.getlist("classification") if c in default_classes]


        rows = get_plans(username, title, selected)

        for row in rows:
            plan_id = row["id"]
            expenses = get_expenses(plan_id)
            total_own_budget += row["budget"]
            plans.append({
                "id": row["id"],
                "title": row["title"],
                "classification": row["classification"],
                "budget": row["budget"],
                "access_code": row["access_code"],
                "expenses": expenses,
                "total": sum(e["expense_amount"] for e in expenses),
            })

        rows = get_shared_plans(username, title, selected)

        for row in rows:
            plan_id = row["id"]
            expenses = get_expenses(plan_id)
            total_shared_budget += row["budget"]
            shared_plans.append({
                "id": row["id"],
                "title": row["title"],
                "classification": row["classification"],
                "budget": row["budget"],
                "owner": row["owner"],
                "expenses": expenses,
                "total": sum(e["expense_amount"] for e in expenses),
            })

    return render_template("profile.html", error=None, username=username,
                            plans=plans, shared_plans=shared_plans,
                            total_own_budget=total_own_budget,
                            total_shared_budget=total_shared_budget, labels=LABELS)

@app.route("/remove_access/<int:plan_id>", methods=["GET"])
def remove_access(plan_id):
    require_login()

    remove_access_from_db(plan_id, session["username"])
    return redirect("/")

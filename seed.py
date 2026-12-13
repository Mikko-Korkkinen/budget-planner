import random
import sqlite3
import secrets
from werkzeug.security import generate_password_hash

random.seed(1)

db = sqlite3.connect("database.db")

db.execute("DELETE FROM users")
db.execute("DELETE FROM bplan")
db.execute("DELETE FROM expenses")
db.execute("DELETE FROM accesses")
db.execute("DELETE FROM comments")

user_count = 1000
bplan_count = 10**5
comment_count = 10**6
classes = ["A", "B", "C", "D"]

password_hash = generate_password_hash("password123")

seen_codes = set()
codes = []
owners = []

for i in range(1, user_count + 1):
    db.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)",
               ["user" + str(i), password_hash])

for i in range(1, bplan_count + 1):
    while True:
        code = secrets.token_hex(3)

        if code not in seen_codes:
            seen_codes.add(code)
            codes.append(code)
            owner = random.randint(1, user_count)
            owners.append(owner)
            break

    db.execute(
        """
        INSERT INTO bplan (title, owner_id, budget, classification, access_code)
        VALUES (?, ?, ?, ?, ?)
        """,
        [str(i), owner, 1000, random.choice(classes), code])

pairs = set()
while len(pairs) < bplan_count:
    user = random.randint(1, user_count)
    plan = random.randint(0, bplan_count - 1)
    if owners[plan] != user:
        pairs.add((user, plan))

for user, plan in pairs:
    db.execute("INSERT INTO accesses (user_id, access_code) VALUES (?, ?)",
               [user, codes[plan]])

for i in range(1, bplan_count + 1):
    for j in range(10):
        db.execute(
            """
            INSERT INTO expenses (bplan_id, expense_title, expense_amount)
            VALUES (?, ?, ?)
            """,
            [i, "expense", random.randint(1, 100)])

for i in range(1, comment_count + 1):
    db.execute("INSERT INTO comments (bplan_id, user_id, comment) VALUES (?, ?, ?)",
               [random.randint(1, bplan_count), random.randint(1, user_count), "comment"])

db.commit()
db.close()

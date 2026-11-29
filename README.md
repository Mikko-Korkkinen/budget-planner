# budget-planner

# Features:

* User is able to create and log into an account.
* User is able to create, edit and delete budget plans.
* User is able to share budget plans to other users using a unique shareable code.
* User is able to gain access to another user's plan using a unique shareable code.
* User has their own private page on the web-app where they can see their own plans and plans that are shared by other users, as well as their statistics including the amount of plans made by the user, the amount of plans that are shared to the user by others as well as the total of accessible plans.
* User is able to name their plans as well as add a budget and expenses to the plan.
* User is able to search for plans by their title.
* Budget plans are classified as one of the following: personal, household, business or other. User is able to choose the classification of the plan.
* User is able to view and add comments to plans that are accessible for the user.
* User is able to delete his own comments.
* User is able to delete comments under a plan that they own.

# Installation:

Install `flask`-library:

```
$ pip install flask
```

Create tables for the database:

```
$ sqlite3 database.db < schema.sql
```

You can start the web-app with the next command:

```
$ flask run
```

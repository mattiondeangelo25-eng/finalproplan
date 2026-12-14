import os
import re
import sqlite3
from contextlib import closing
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash, generate_password_hash


EMAIL_PATTERN = re.compile(
    r"^(?=.{1,254}$)(?=.{1,64}@)"
    r"[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+"
    r"(?:\.[A-Za-z0-9!#$%&'*+/=?^_`{|}~-]+)*"
    r"@(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+"
    r"[A-Za-z]{2,63}$"
)


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY") or os.urandom(32),
        DATABASE=os.environ.get(
            "DATABASE_PATH", str(Path(app.instance_path) / "users.sqlite")
        ),
    )
    if test_config:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(parents=True, exist_ok=True)

    def initialize_database():
        with closing(sqlite3.connect(app.config["DATABASE"])) as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS books (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    author TEXT NOT NULL,
                    borrowed_by INTEGER,
                    borrowed_at TEXT,
                    FOREIGN KEY (borrowed_by) REFERENCES users(id)
                )
                """
            )
            connection.commit()

    initialize_database()

    @app.get("/")
    def index():
        if "user_id" not in session:
            return redirect(url_for("login"))

        with closing(sqlite3.connect(app.config["DATABASE"])) as connection:
            connection.row_factory = sqlite3.Row
            books = connection.execute(
                """
                SELECT books.id, books.title, books.author, books.borrowed_at,
                       users.email AS borrower_email
                FROM books
                LEFT JOIN users ON users.id = books.borrowed_by
                ORDER BY books.id DESC
                """
            ).fetchall()

        return render_template("index.html", email=session["email"], books=books)

    @app.route("/signup", methods=["GET", "POST"])
    def signup():
        if "user_id" in session:
            return redirect(url_for("index"))

        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            if not EMAIL_PATTERN.fullmatch(email):
                flash("Enter a valid email address.", "error")
            elif len(password) < 8:
                flash("Password must be at least 8 characters long.", "error")
            else:
                try:
                    with closing(sqlite3.connect(app.config["DATABASE"])) as connection:
                        cursor = connection.execute(
                            "INSERT INTO users (email, password_hash) VALUES (?, ?)",
                            (email, generate_password_hash(password)),
                        )
                        user_id = cursor.lastrowid
                        connection.commit()
                except sqlite3.IntegrityError:
                    flash("An account with that email already exists.", "error")
                else:
                    session["user_id"] = user_id
                    session["email"] = email
                    flash("Registration successful. Welcome!", "success")
                    return redirect(url_for("index"))

        return render_template("signup.html", email=request.form.get("email", ""))

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if "user_id" in session:
            return redirect(url_for("index"))

        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "")

            with closing(sqlite3.connect(app.config["DATABASE"])) as connection:
                connection.row_factory = sqlite3.Row
                user = connection.execute(
                    "SELECT id, email, password_hash FROM users WHERE email = ?",
                    (email,),
                ).fetchone()

            if user and check_password_hash(user["password_hash"], password):
                session["user_id"] = user["id"]
                session["email"] = user["email"]
                flash("Signed in successfully.", "success")
                return redirect(url_for("index"))

            flash("Invalid email or password.", "error")

        return render_template("signup.html", email=request.form.get("email", ""), login=True)

    @app.post("/books")
    @app.post("/add-book")
    def add_book():
        if "user_id" not in session:
            return redirect(url_for("login"))

        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()
        if not title or not author:
            flash("Enter both a book title and author.", "error")
        else:
            with closing(sqlite3.connect(app.config["DATABASE"])) as connection:
                connection.execute(
                    "INSERT INTO books (title, author) VALUES (?, ?)",
                    (title, author),
                )
                connection.commit()
            flash("Book added to the inventory.", "success")

        return redirect(url_for("index"))

    @app.post("/books/<int:book_id>/borrow")
    @app.post("/borrow/<int:book_id>")
    def borrow_book(book_id):
        if "user_id" not in session:
            return redirect(url_for("login"))

        with closing(sqlite3.connect(app.config["DATABASE"])) as connection:
            book = connection.execute(
                "SELECT borrowed_by FROM books WHERE id = ?", (book_id,)
            ).fetchone()
            if book is None:
                flash("Book not found.", "error")
            elif book[0] is not None:
                flash("That book is already borrowed.", "error")
            else:
                connection.execute(
                    "UPDATE books SET borrowed_by = ?, borrowed_at = CURRENT_TIMESTAMP WHERE id = ?",
                    (session["user_id"], book_id),
                )
                connection.commit()
                flash("Book borrowed.", "success")

        return redirect(url_for("index"))

    @app.post("/books/<int:book_id>/return")
    @app.post("/return/<int:book_id>")
    def return_book(book_id):
        if "user_id" not in session:
            return redirect(url_for("login"))

        with closing(sqlite3.connect(app.config["DATABASE"])) as connection:
            book = connection.execute(
                "SELECT borrowed_by FROM books WHERE id = ?", (book_id,)
            ).fetchone()
            if book is None:
                flash("Book not found.", "error")
            elif book[0] != session["user_id"]:
                flash("Only the borrowing user can return this book.", "error")
            else:
                connection.execute(
                    "UPDATE books SET borrowed_by = NULL, borrowed_at = NULL WHERE id = ?",
                    (book_id,),
                )
                connection.commit()
                flash("Book returned.", "success")

        return redirect(url_for("index"))

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("signup"))

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))

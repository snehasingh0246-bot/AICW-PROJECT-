import sqlite3
from pathlib import Path
from flask import Flask, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from diet_recommender import generate_diet_plan
from exercise_recommender import generate_exercise_plan
from chatbot import get_chatbot_response

# Create Flask application
app = Flask(__name__)
import os
app.secret_key = os.environ.get("SECRET_KEY", "development-only-change-this-key")

# Database file location
DATABASE = Path(__file__).parent / "database" / "diet_planner.db"

# Connect to SQLite database
def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# Create database tables
def init_db():
    conn = get_db_connection()

    # Users table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # User profiles table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS profiles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            age INTEGER NOT NULL,
            height REAL,
            weight REAL,
            activity TEXT NOT NULL,
            schedule TEXT NOT NULL,
            diet TEXT NOT NULL,
            allergies TEXT,
            budget REAL,
            exercise_time TEXT NOT NULL,
            goal TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    conn.commit()
    conn.close()

# Home page
@app.route("/")
def home():
    return render_template("index.html")

# Login page
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        # Get login details
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        # Check whether fields are filled
        if not email or not password:
            flash("Please enter both email and password.", "error")
            return redirect(url_for("login"))

        # Find user in database
        conn = get_db_connection()

        user = conn.execute(
            "SELECT * FROM users WHERE email = ?",
            (email,)
        ).fetchone()

        conn.close()

        # Verify password
        if user and check_password_hash(user["password"], password):

            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            flash("Login successful! Welcome back.", "success")
            return redirect(url_for("profile"))

        else:
            flash("Invalid email or password.", "error")
            return redirect(url_for("login"))

    return render_template("login.html")

# Registration page
@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        # Get form details
        name = request.form.get("fullname", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Check whether all fields are filled
        if not name or not email or not password or not confirm_password:
            flash("Please fill in all fields.", "error")
            return redirect(url_for("register"))

        # Check password length
        if len(password) < 8:
            flash("Password must contain at least 8 characters.", "error")
            return redirect(url_for("register"))

        # Check whether passwords match
        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return redirect(url_for("register"))

        # Hash the password
        hashed_password = generate_password_hash(password)

        # Save user details in database
        conn = get_db_connection()

        try:
            existing_user = conn.execute(
                "SELECT id FROM users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing_user:
                flash("This email is already registered.", "error")
                return redirect(url_for("register"))

            conn.execute(
                "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
                (name, email, hashed_password)
            )

            conn.commit()

            flash("Account created successfully! Please login.", "success")
            return redirect(url_for("login"))

        except sqlite3.IntegrityError:
            flash("This email is already registered.", "error")
            return redirect(url_for("register"))

        finally:
            conn.close()

    return render_template("register.html")

# User Profile page
@app.route("/profile", methods=["GET", "POST"])
def profile():

    # Check whether the user is logged in
    if "user_id" not in session:
        flash("Please login to access your profile.", "error")
        return redirect(url_for("login"))

    if request.method == "POST":

        # Get profile information
        age = request.form.get("age", "").strip()
        height = request.form.get("height", "").strip()
        weight = request.form.get("weight", "").strip()
        activity = request.form.get("activity", "")
        schedule = request.form.get("schedule", "")
        diet = request.form.get("diet", "")
        allergies = request.form.get("allergies", "").strip()
        budget = request.form.get("budget", "").strip()
        exercise_time = request.form.get("exercise_time", "")
        goal = request.form.get("goal", "")

        # Check consent
        if "consent" not in request.form:
            flash("Please provide your consent.", "error")
            return redirect(url_for("profile"))

        # Check required fields
        if not all([age, activity, schedule, diet, exercise_time, goal]):
            flash("Please complete all required fields.", "error")
            return redirect(url_for("profile"))

        try:
            age = int(age)
            height = float(height) if height else None
            weight = float(weight) if weight else None
            budget = float(budget) if budget else None

            if age < 18 or age > 100:
                raise ValueError

            if height is not None and not 100 <= height <= 250:
                raise ValueError

            if weight is not None and not 20 <= weight <= 300:
                raise ValueError

            if budget is not None and budget < 0:
                raise ValueError

        except ValueError:
            flash("Please enter valid profile details.", "error")
            return redirect(url_for("profile"))

        # Connect to database
        conn = get_db_connection()

        try:
            existing_profile = conn.execute(
                "SELECT id FROM profiles WHERE user_id = ?",
                (session["user_id"],)
            ).fetchone()

            if existing_profile:

                # Update existing profile
                conn.execute("""
                    UPDATE profiles
                    SET age = ?, height = ?, weight = ?,
                        activity = ?, schedule = ?, diet = ?,
                        allergies = ?, budget = ?,
                        exercise_time = ?, goal = ?
                    WHERE user_id = ?
                """, (
                    age, height, weight, activity, schedule,
                    diet, allergies, budget, exercise_time,
                    goal, session["user_id"]
                ))

            else:

                # Save new profile
                conn.execute("""
                    INSERT INTO profiles (
                        user_id, age, height, weight,
                        activity, schedule, diet,
                        allergies, budget, exercise_time, goal
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    session["user_id"], age, height, weight,
                    activity, schedule, diet, allergies,
                    budget, exercise_time, goal
                ))

            conn.commit()

            flash("Your profile has been saved successfully!", "success")
            return redirect(url_for("profile"))

        finally:
            conn.close()

        # Retrieve the logged-in user's saved profile
    conn = get_db_connection()

    saved_profile = conn.execute(
        "SELECT * FROM profiles WHERE user_id = ?",
        (session["user_id"],)
        ).fetchone()

    print("Logged-in User ID:", session["user_id"])
    print("Retrieved Profile Data:", dict(saved_profile) if saved_profile else None)

    conn.close()

    # Display the profile page with saved information
    return render_template("profile.html", saved_profile=saved_profile)

# Diet Planner page
@app.route("/diet")
def diet():

    if "user_id" not in session:
        flash("Please login to access the Diet Planner.", "error")
        return redirect(url_for("login"))

    # Retrieve the user's saved profile
    conn = get_db_connection()

    saved_profile = conn.execute(
        "SELECT * FROM profiles WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()

    conn.close()

    # Check whether the user has completed their profile
    if not saved_profile:
        flash("Please complete your profile first.", "error")
        return redirect(url_for("profile"))

    # Generate personalised diet recommendations
    diet_plan = generate_diet_plan(saved_profile)

    return render_template(
        "diet.html",
        saved_profile=saved_profile,
        diet_plan=diet_plan
    )

    # Retrieve the user's saved profile
    conn = get_db_connection()

    saved_profile = conn.execute(
        "SELECT * FROM profiles WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()

    conn.close()

    # Display the Diet Planner page
    return render_template("diet.html", saved_profile=saved_profile)



# Exercise Planner page
@app.route("/exercise")
def exercise():

    # Check whether the user is logged in
    if "user_id" not in session:
        flash("Please login to access the Exercise Planner.", "error")
        return redirect(url_for("login"))

    # Retrieve the user's saved profile
    conn = get_db_connection()

    saved_profile = conn.execute(
        "SELECT * FROM profiles WHERE user_id = ?",
        (session["user_id"],)
    ).fetchone()

    conn.close()

    # Check whether the user has completed their profile
    if not saved_profile:
        flash("Please complete your profile first.", "error")
        return redirect(url_for("profile"))

    # Generate personalised exercise recommendations
    exercise_plan = generate_exercise_plan(saved_profile)

    # Display the Exercise Planner with recommendations
    return render_template(
        "exercise.html",
        saved_profile=saved_profile,
        exercise_plan=exercise_plan
    )

# Chatbot page
@app.route("/chatbot", methods=["GET", "POST"])
def chatbot():

    # Check whether the user is logged in
    if "user_id" not in session:
        flash("Please login to access the Wellness Assistant.", "error")
        return redirect(url_for("login"))

    response = None
    user_message = ""

    # Handle the user's question
    if request.method == "POST":

        user_message = request.form.get("message", "").strip()

        if user_message:
            response = get_chatbot_response(user_message)

    return render_template(
        "chatbot.html",
        response=response,
        user_message=user_message
    )

# Logout page
@app.route("/logout")
def logout():

    # Clear the user's login session
    session.clear()

    flash("You have been logged out successfully.", "success")
    return redirect(url_for("login"))

# Run the application
if __name__ == "__main__":
    init_db()
    print("Database initialized successfully!")

    app.run(debug=False)
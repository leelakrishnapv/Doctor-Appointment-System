from flask import Flask, render_template, request, redirect, session
import sqlite3
import pandas as pd

app = Flask(__name__)
app.secret_key = "secret123"


def get_conn():
    return sqlite3.connect("hospital.db")


# ---------------- HOME / LOGIN ----------------
@app.route("/")
def home():
    return render_template("login.html")


@app.route("/login", methods=["POST"])
def login():
    username = request.form["username"]
    password = request.form["password"]

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT role FROM users WHERE username=? AND password=?",
        (username, password)
    )
    user = cur.fetchone()
    conn.close()

    if user:
        session["user"] = username
        session["role"] = user[0]
        return redirect("/patient" if user[0] == "patient" else "/doctor")

    return render_template("login.html", error="Invalid credentials")


# ---------------- REGISTER ----------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "GET":
        return render_template("register.html")

    username = request.form["username"]
    password = request.form["password"]
    role = request.form["role"]
    specialization = request.form.get("specialization")
    hospital_id = request.form.get("hospital_id")

    conn = get_conn()
    cur = conn.cursor()

    # check duplicate username
    cur.execute("SELECT id FROM users WHERE username=?", (username,))
    if cur.fetchone():
        conn.close()
        return render_template("register.html", error="Username already exists")

    # doctor validation
    if role == "doctor":
        if not specialization or not hospital_id:
            conn.close()
            return render_template(
                "register.html",
                error="Doctor must provide specialization and hospital ID"
            )

        cur.execute(
            "INSERT INTO doctors (name, specialization, hospital_id) VALUES (?,?,?)",
            (username, specialization, hospital_id)
        )

    # insert user
    cur.execute(
        "INSERT INTO users (username, password, role) VALUES (?,?,?)",
        (username, password, role)
    )

    conn.commit()
    conn.close()

    return render_template(
        "register.html",
        success="Registration successful. Please login."
    )


# ---------------- PATIENT ----------------
@app.route("/patient")
def patient():
    if "user" not in session or session["role"] != "patient":
        return redirect("/")

    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT DISTINCT specialization FROM doctors")
    specializations = [row[0] for row in cur.fetchall()]
    conn.close()

    return render_template("patient_home.html", specializations=specializations)


@app.route("/profile")
def profile():
    if "user" not in session or session["role"] != "patient":
        return redirect("/")

    conn = get_conn()
    df = pd.read_sql(
        "SELECT doctor, specialization, date, time, status FROM appointments WHERE patient=?",
        conn,
        params=(session["user"],)
    )
    conn.close()

    return render_template(
        "profile.html",
        username=session["user"],
        table=df.to_html(index=False)
    )


@app.route("/get_doctors/<specialization>")
def get_doctors(specialization):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT name FROM doctors WHERE specialization=?",
        (specialization,)
    )
    doctors = [row[0] for row in cur.fetchall()]
    conn.close()
    return {"doctors": doctors}


@app.route("/book", methods=["POST"])
def book():
    if "user" not in session or session["role"] != "patient":
        return redirect("/")

    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        INSERT INTO appointments
        (patient, doctor, specialization, date, time, status)
        VALUES (?,?,?,?,?,?)
    """, (
        session["user"],
        request.form["doctor"],
        request.form["specialization"],
        request.form["date"],
        request.form["time"],
        "Pending"
    ))

    conn.commit()
    conn.close()

    return redirect("/patient?success=1")


# ---------------- DOCTOR ----------------
@app.route("/doctor")
def doctor():
    if "user" not in session or session["role"] != "doctor":
        return redirect("/")

    conn = get_conn()
    df = pd.read_sql("SELECT * FROM appointments", conn)
    conn.close()

    return render_template(
        "doctor_home.html",
        table=df.to_html(index=False)
    )


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)


import sqlite3
from flask import (
    Flask, render_template, request,
    redirect, url_for, abort
)
from database import get_db_connection, init_db

app = Flask(__name__)

init_db()


@app.route("/")
def home():
    search = request.args.get("search", "").strip()

    conn = get_db_connection()

    students = conn.execute(
        """
        SELECT * FROM students
        WHERE name LIKE ? OR roll_number LIKE ?
        ORDER BY id DESC
        """,
        (f"%{search}%", f"%{search}%")
    ).fetchall()

    # Dashboard analytics
    statistics = conn.execute(
        """
        SELECT
            COUNT(*) AS total,
            COUNT(DISTINCT department) AS total_departments,
            COALESCE(AVG(semester), 0) AS average_semester
        FROM students
        """
    ).fetchone()

    conn.close()

    return render_template(
        "index.html",
        students=students,
        total=statistics["total"],
        total_departments=statistics["total_departments"],
        average_semester=round(statistics["average_semester"], 1),
        matching_records=len(students),
        search=search
    )


@app.route("/add", methods=["GET", "POST"])
def add_student():
    error = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        roll_number = request.form.get("roll_number", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        semester = request.form.get("semester", "").strip()

        if not all([name, roll_number, email, department, semester]):
            error = "All fields are required."

        elif not semester.isdecimal() or not 1 <= int(semester) <= 8:
            error = "Semester must be between 1 and 8."

        else:
            conn = get_db_connection()

            try:
                conn.execute(
                    """
                    INSERT INTO students
                    (name, roll_number, email, department, semester)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (name, roll_number, email, department, int(semester))
                )

                conn.commit()
                return redirect(url_for("home"))

            except sqlite3.IntegrityError:
                error = "This roll number already exists."

            finally:
                conn.close()

    return render_template("add_student.html", error=error)


@app.route("/edit/<int:student_id>", methods=["GET", "POST"])
def edit_student(student_id):
    conn = get_db_connection()

    student = conn.execute(
        "SELECT * FROM students WHERE id = ?",
        (student_id,)
    ).fetchone()

    if student is None:
        conn.close()
        abort(404)

    error = None

    if request.method == "POST":
        name = request.form.get("name", "").strip()
        roll_number = request.form.get("roll_number", "").strip()
        email = request.form.get("email", "").strip()
        department = request.form.get("department", "").strip()
        semester = request.form.get("semester", "").strip()

        if not all([name, roll_number, email, department, semester]):
            error = "All fields are required."

        elif not semester.isdecimal() or not 1 <= int(semester) <= 8:
            error = "Semester must be between 1 and 8."

        else:
            try:
                conn.execute(
                    """
                    UPDATE students
                    SET name = ?, roll_number = ?,
                        email = ?, department = ?, semester = ?
                    WHERE id = ?
                    """,
                    (
                        name, roll_number, email,
                        department, int(semester), student_id
                    )
                )

                conn.commit()
                conn.close()

                return redirect(url_for("home"))

            except sqlite3.IntegrityError:
                error = "This roll number already exists."

    conn.close()

    return render_template(
        "edit_student.html",
        student=student,
        error=error
    )


@app.route("/delete/<int:student_id>", methods=["POST"])
def delete_student(student_id):
    conn = get_db_connection()

    conn.execute(
        "DELETE FROM students WHERE id = ?",
        (student_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("home"))


@app.route("/health")
def health():
    return {"status": "healthy"}, 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)

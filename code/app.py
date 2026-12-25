import logging
import os

import psycopg
from dotenv import load_dotenv
from flask import Flask, jsonify, request
from psycopg.rows import dict_row

load_dotenv()

app = Flask(__name__)

PORT = int(os.getenv("PORT", "5000"))
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()
DATABASE_URL = os.getenv("DATABASE_URL")

logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("students-api")

API_PREFIX = "/api/v1"
FIELDS = ("name", "age", "course")


def get_conn():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


@app.get("/healthcheck")
def healthcheck():
    return jsonify({"status": "ok"}), 200


@app.post(f"{API_PREFIX}/students")
def add_student():
    data = request.get_json(silent=True) or {}
    if not data.get("name"):
        logger.warning("Rejected student create: name missing")
        return jsonify({"error": "name is required"}), 400
    with get_conn() as conn:
        student = conn.execute(
            "INSERT INTO students (name, age, course) VALUES (%s, %s, %s) "
            "RETURNING id, name, age, course",
            (data.get("name"), data.get("age"), data.get("course")),
        ).fetchone()
    logger.info("Created student id=%d", student["id"])
    return jsonify(student), 201


@app.get(f"{API_PREFIX}/students")
def get_students():
    with get_conn() as conn:
        students = conn.execute(
            "SELECT id, name, age, course FROM students ORDER BY id"
        ).fetchall()
    logger.debug("Listing %d students", len(students))
    return jsonify(students)


@app.get(f"{API_PREFIX}/students/<int:student_id>")
def get_student(student_id):
    with get_conn() as conn:
        student = conn.execute(
            "SELECT id, name, age, course FROM students WHERE id = %s",
            (student_id,),
        ).fetchone()
    if student is None:
        logger.warning("Student id=%d not found", student_id)
        return jsonify({"error": "student not found"}), 404
    return jsonify(student)


@app.put(f"{API_PREFIX}/students/<int:student_id>")
def update_student(student_id):
    data = request.get_json(silent=True) or {}
    with get_conn() as conn:
        student = conn.execute(
            "UPDATE students SET name = COALESCE(%s, name), "
            "age = COALESCE(%s, age), course = COALESCE(%s, course) "
            "WHERE id = %s RETURNING id, name, age, course",
            (data.get("name"), data.get("age"), data.get("course"), student_id),
        ).fetchone()
    if student is None:
        logger.warning("Update failed: student id=%d not found", student_id)
        return jsonify({"error": "student not found"}), 404
    logger.info("Updated student id=%d", student_id)
    return jsonify(student)


@app.delete(f"{API_PREFIX}/students/<int:student_id>")
def delete_student(student_id):
    with get_conn() as conn:
        deleted = conn.execute(
            "DELETE FROM students WHERE id = %s RETURNING id",
            (student_id,),
        ).fetchone()
    if deleted is None:
        logger.warning("Delete failed: student id=%d not found", student_id)
        return jsonify({"error": "student not found"}), 404
    logger.info("Deleted student id=%d", student_id)
    return "", 204


if __name__ == "__main__":
    app.run(port=PORT, debug=DEBUG)

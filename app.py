import logging
import os

from dotenv import load_dotenv
from flask import Flask, jsonify, request

load_dotenv()
app = Flask(__name__)

PORT = int(os.getenv("PORT", "5000"))
DEBUG = os.getenv("DEBUG", "false").lower() == "true"
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

logging.basicConfig(
    level=LOG_LEVEL,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger("students-api")

API_PREFIX = "/api/v1"
students = {}
next_id = 1


@app.get("/healthcheck")
def healthcheck():
    return jsonify({"status": "ok"}), 200


@app.post(f"{API_PREFIX}/students")
def add_student():
    global next_id
    data = request.get_json(silent=True)
    if not data or "name" not in data:
        logger.warning("Rejected student create: name missing")
        return jsonify({"error": "name is required"}), 400
    student = {"id": next_id, **data}
    students[next_id] = student
    logger.info("Created student id=%d", next_id)
    next_id += 1
    return jsonify(student), 201


@app.get(f"{API_PREFIX}/students")
def get_students():
    logger.debug("Listing %d students", len(students))
    return jsonify(list(students.values()))


@app.get(f"{API_PREFIX}/students/<int:student_id>")
def get_student(student_id):
    student = students.get(student_id)
    if student is None:
        logger.warning("Student id=%d not found", student_id)
        return jsonify({"error": "student not found"}), 404
    return jsonify(student)


@app.put(f"{API_PREFIX}/students/<int:student_id>")
def update_student(student_id):
    student = students.get(student_id)
    if student is None:
        logger.warning("Update failed: student id=%d not found", student_id)
        return jsonify({"error": "student not found"}), 404
    data = request.get_json(silent=True) or {}
    data.pop("id", None)
    student.update(data)
    logger.info("Updated student id=%d", student_id)
    return jsonify(student)


@app.delete(f"{API_PREFIX}/students/<int:student_id>")
def delete_student(student_id):
    if student_id not in students:
        logger.warning("Delete failed: student id=%d not found", student_id)
        return jsonify({"error": "student not found"}), 404
    del students[student_id]
    logger.info("Deleted student id=%d", student_id)
    return "", 204


if __name__ == "__main__":
    app.run(port=PORT, debug=DEBUG)

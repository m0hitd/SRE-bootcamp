from flask import Flask, jsonify, request

app = Flask(__name__)

students = {}
next_id = 1


@app.post("/students")
def add_student():
    global next_id
    data = request.get_json(silent=True)
    if not data or "name" not in data:
        return jsonify({"error": "name is required"}), 400
    student = {"id": next_id, **data}
    students[next_id] = student
    next_id += 1
    return jsonify(student), 201


@app.get("/students")
def get_students():
    return jsonify(list(students.values()))


@app.get("/students/<int:student_id>")
def get_student(student_id):
    student = students.get(student_id)
    if student is None:
        return jsonify({"error": "student not found"}), 404
    return jsonify(student)


@app.put("/students/<int:student_id>")
def update_student(student_id):
    student = students.get(student_id)
    if student is None:
        return jsonify({"error": "student not found"}), 404
    data = request.get_json(silent=True) or {}
    data.pop("id", None)
    student.update(data)
    return jsonify(student)


@app.delete("/students/<int:student_id>")
def delete_student(student_id):
    if student_id not in students:
        return jsonify({"error": "student not found"}), 404
    del students[student_id]
    return "", 204


if __name__ == "__main__":
    app.run(port=5000, debug=True)

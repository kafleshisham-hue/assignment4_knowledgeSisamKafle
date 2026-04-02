from flask import Blueprint, jsonify, request
import models

bp = Blueprint("tasks", __name__)


@bp.route("/api/tasks", methods=["GET"])
def list_tasks():
    q = request.args.get("q", "").strip()
    if q:
        return jsonify(models.search_tasks(q))
    return jsonify(models.get_all_tasks())


@bp.route("/api/tasks", methods=["POST"])
def create_task():
    data = request.get_json()
    if not data or not data.get("title"):
        return jsonify({"error": "title is required"}), 400
    task = models.create_task(
        title=data["title"],
        description=data.get("description"),
        due_date=data.get("due_date"),
    )
    return jsonify(task), 201


@bp.route("/api/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    data = request.get_json()
    task = models.update_task(task_id, **data)
    if task is None:
        return jsonify({"error": "not found"}), 404
    return jsonify(task)


@bp.route("/api/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    deleted = models.delete_task(task_id)
    if not deleted:
        return jsonify({"error": "not found"}), 404
    return "", 204

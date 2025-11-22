from flask import Blueprint, request, jsonify
from services.task_service import (
    create_task, get_tasks, update_task, delete_task
)

task_bp = Blueprint("task_bp", __name__)


# CREATE TASK

@task_bp.route("/createtasks", methods=["POST"])
def create():
    data = request.json
    result = create_task(data)

    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]

    return jsonify(result), 201



# GET TASKS (pagination + filters)

@task_bp.route("/gettasks", methods=["GET"])
def get():
    page = int(request.args.get("page", 1))
    limit = int(request.args.get("limit", 5))
    status = request.args.get("status")
    priority = request.args.get("priority")
    
    tasks = get_tasks(page, limit, status, priority)

    return jsonify({
        "page": page,
        "limit": limit,
        "count": len(tasks),
        "tasks": tasks
    })


# UPDATE TASK

@task_bp.route("/updatetasks/<int:task_id>", methods=["PUT"])
def update(task_id):
    data = request.json
    result = update_task(task_id, data)

    if isinstance(result, tuple):
        return jsonify(result[0]), result[1]

    return jsonify(result)



# DELETE TASK

@task_bp.route("/deletetasks/<int:task_id>", methods=["DELETE"])
def delete(task_id):
    deleted = delete_task(task_id)

    if deleted is None:
        return jsonify({"message": "Task not found"}), 404

    return jsonify({"message": "Task deleted", "task": deleted})



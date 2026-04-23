from datetime import datetime, timezone
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app import db
from app.models.task import Task, Priority, Status

tasks_bp = Blueprint("tasks", __name__)


def parse_due_date(due_date_str):
    """Parse ISO 8601 date string to datetime."""
    if not due_date_str:
        return None
    try:
        return datetime.fromisoformat(due_date_str.replace("Z", "+00:00"))
    except ValueError:
        return False  # Signal parse error


@tasks_bp.route("", methods=["GET"])
@jwt_required()
def get_tasks():
    """
    Get all tasks for the current user.
    Query params: status, priority, page, per_page, sort_by, order
    """
    user_id = get_jwt_identity()

    query = Task.query.filter_by(user_id=user_id)

    # Filters
    status = request.args.get("status")
    if status:
        try:
            query = query.filter_by(status=Status(status))
        except ValueError:
            return jsonify({"error": f"Invalid status. Choose from: {[s.value for s in Status]}"}), 400

    priority = request.args.get("priority")
    if priority:
        try:
            query = query.filter_by(priority=Priority(priority))
        except ValueError:
            return jsonify({"error": f"Invalid priority. Choose from: {[p.value for p in Priority]}"}), 400

    # Sorting
    sort_by = request.args.get("sort_by", "created_at")
    order = request.args.get("order", "desc")
    sort_column = getattr(Task, sort_by, Task.created_at)
    query = query.order_by(sort_column.desc() if order == "desc" else sort_column.asc())

    # Pagination
    page = request.args.get("page", 1, type=int)
    per_page = min(request.args.get("per_page", 20, type=int), 100)
    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    return jsonify(
        {
            "tasks": [task.to_dict() for task in pagination.items],
            "pagination": {
                "page": page,
                "per_page": per_page,
                "total": pagination.total,
                "pages": pagination.pages,
                "has_next": pagination.has_next,
                "has_prev": pagination.has_prev,
            },
        }
    )


@tasks_bp.route("/<int:task_id>", methods=["GET"])
@jwt_required()
def get_task(task_id):
    """Get a single task by ID."""
    user_id = get_jwt_identity()
    task = Task.query.filter_by(id=task_id, user_id=user_id).first_or_404(
        description="Task not found"
    )
    return jsonify({"task": task.to_dict()})


@tasks_bp.route("", methods=["POST"])
@jwt_required()
def create_task():
    """Create a new task."""
    user_id = get_jwt_identity()
    data = request.get_json()

    if not data:
        return jsonify({"error": "No data provided"}), 400

    title = data.get("title", "").strip()
    if not title:
        return jsonify({"error": "title is required"}), 400
    if len(title) > 200:
        return jsonify({"error": "title must be 200 characters or fewer"}), 400

    # Validate priority
    priority_str = data.get("priority", Priority.MEDIUM.value)
    try:
        priority = Priority(priority_str)
    except ValueError:
        return jsonify({"error": f"Invalid priority. Choose from: {[p.value for p in Priority]}"}), 400

    # Validate status
    status_str = data.get("status", Status.TODO.value)
    try:
        status = Status(status_str)
    except ValueError:
        return jsonify({"error": f"Invalid status. Choose from: {[s.value for s in Status]}"}), 400

    # Parse due date
    due_date = parse_due_date(data.get("due_date"))
    if due_date is False:
        return jsonify({"error": "Invalid due_date format. Use ISO 8601 (e.g. 2024-12-31T23:59:59)"}), 400

    task = Task(
        title=title,
        description=data.get("description"),
        priority=priority,
        status=status,
        due_date=due_date,
        user_id=user_id,
    )
    db.session.add(task)
    db.session.commit()

    return jsonify({"message": "Task created", "task": task.to_dict()}), 201


@tasks_bp.route("/<int:task_id>", methods=["PUT", "PATCH"])
@jwt_required()
def update_task(task_id):
    """Update a task (full or partial)."""
    user_id = get_jwt_identity()
    task = Task.query.filter_by(id=task_id, user_id=user_id).first_or_404(
        description="Task not found"
    )

    data = request.get_json()
    if not data:
        return jsonify({"error": "No data provided"}), 400

    if "title" in data:
        title = data["title"].strip()
        if not title:
            return jsonify({"error": "title cannot be empty"}), 400
        if len(title) > 200:
            return jsonify({"error": "title must be 200 characters or fewer"}), 400
        task.title = title

    if "description" in data:
        task.description = data["description"]

    if "priority" in data:
        try:
            task.priority = Priority(data["priority"])
        except ValueError:
            return jsonify({"error": f"Invalid priority. Choose from: {[p.value for p in Priority]}"}), 400

    if "status" in data:
        try:
            new_status = Status(data["status"])
        except ValueError:
            return jsonify({"error": f"Invalid status. Choose from: {[s.value for s in Status]}"}), 400

        # Auto-set completed_at timestamp
        if new_status == Status.DONE and task.status != Status.DONE:
            task.completed_at = datetime.now(timezone.utc)
        elif new_status != Status.DONE:
            task.completed_at = None

        task.status = new_status

    if "due_date" in data:
        due_date = parse_due_date(data["due_date"])
        if due_date is False:
            return jsonify({"error": "Invalid due_date format. Use ISO 8601"}), 400
        task.due_date = due_date

    task.updated_at = datetime.now(timezone.utc)
    db.session.commit()

    return jsonify({"message": "Task updated", "task": task.to_dict()})


@tasks_bp.route("/<int:task_id>", methods=["DELETE"])
@jwt_required()
def delete_task(task_id):
    """Delete a task."""
    user_id = get_jwt_identity()
    task = Task.query.filter_by(id=task_id, user_id=user_id).first_or_404(
        description="Task not found"
    )
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "Task deleted successfully"})


@tasks_bp.route("/stats", methods=["GET"])
@jwt_required()
def get_stats():
    """Get task statistics for current user."""
    user_id = get_jwt_identity()

    stats = {}
    for status in Status:
        stats[status.value] = Task.query.filter_by(user_id=user_id, status=status).count()

    priority_stats = {}
    for priority in Priority:
        priority_stats[priority.value] = Task.query.filter_by(
            user_id=user_id, priority=priority
        ).count()

    overdue = Task.query.filter(
        Task.user_id == user_id,
        Task.due_date < datetime.now(timezone.utc),
        Task.status.notin_([Status.DONE, Status.ARCHIVED]),
    ).count()

    return jsonify(
        {
            "by_status": stats,
            "by_priority": priority_stats,
            "overdue": overdue,
            "total": sum(stats.values()),
        }
    )

from models.db import get_connection
from datetime import datetime

Statuses = ["to-do", "in-progress", "done"]

def validate_task(data):
    errors = []

    if "title" not in data or len(data["title"].strip()) == 0:
        errors.append("Title is required.")

    if "priority" in data:
        if not (1 <= int(data["priority"]) <= 5):
            errors.append("Priority must be between 1 and 5.")

    if "status" in data:
        if data["status"] not in Statuses:
            errors.append("Invalid status value.")

    return errors



# Create Task

def create_task(data):
    errors = validate_task(data)
    if errors:
        return {"errors": errors}, 400

    conn = get_connection()
    cur = conn.cursor()

    query = """
        INSERT INTO tasks (title, description, status, priority, due_date)
        VALUES (%s, %s, %s, %s, %s)
        RETURNING *;
    """

    cur.execute(query, (
        data.get("title"),
        data.get("description"),
        data.get("status", "to-do"),
        data.get("priority", 3),
        data.get("due_date"),
    ))

    new_task = cur.fetchone()

    conn.commit()
    cur.close()
    conn.close()

    return new_task


# Get Tasks (with pagination + filters)

def get_tasks(page=1, limit=5, status=None, priority=None):
    offset = (page - 1) * limit

    conn = get_connection()
    cur = conn.cursor()

    base_query = "SELECT * FROM tasks WHERE 1=1"
    params = []

    if status:
        base_query += " AND status = %s"
        params.append(status)

    if priority:
        base_query += " AND priority = %s"
        params.append(priority)

    base_query += " ORDER BY created_at DESC LIMIT %s OFFSET %s"
    params.extend([limit, offset])

    print("Final Query:", base_query)
    print("With Parameters:", params)
    cur.execute(base_query, params)
    tasks = cur.fetchall()

    cur.close()
    conn.close()

    return tasks



# Update Task

def update_task(task_id, data):
    errors = validate_task(data)
    if errors:
        return {"errors": errors}, 400

    conn = get_connection()
    cur = conn.cursor()

    query = """
        UPDATE tasks 
        SET title=%s, description=%s, status=%s, priority=%s,
            due_date=%s, updated_at=%s
        WHERE id=%s RETURNING *;
    """

    cur.execute(query, (
        data.get("title"),
        data.get("description"),
        data.get("status"),
        data.get("priority"),
        data.get("due_date"),
        datetime.now(),
        task_id
    ))

    task = cur.fetchone()
    conn.commit()
    cur.close()
    conn.close()

    return task



# Delete Task

def delete_task(task_id):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("DELETE FROM tasks WHERE id=%s RETURNING *;", (task_id,))
    deleted = cur.fetchone()

    conn.commit()
    cur.close()
    conn.close()

    return deleted

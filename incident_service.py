from datetime import datetime
from database import get_connection
from models import Incident, Comment
 
 
def _now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
 
 
# ---------------------------------------------------------------------------
# Incidents
# ---------------------------------------------------------------------------
 
def create_incident(title, description, priority, created_by, assigned_to):
    conn = get_connection()
    cursor = conn.cursor()
 
    cursor.execute(
        """
        INSERT INTO incidents
        (title, description, priority, status, created_by, assigned_to, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
        (title, description, priority, "Open", created_by, assigned_to, _now())
    )
 
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
 
    print("Incident created successfully.")
    return new_id
 
 
def view_incidents():
    """Return a list of all incidents (as Incident objects), including
    those with no creator/assignee, using LEFT JOIN so nothing is dropped."""
    conn = get_connection()
    cursor = conn.cursor()
 
    cursor.execute("""
        SELECT
            i.id, i.title, i.description, i.priority, i.status,
            i.created_by, i.assigned_to, i.created_at, i.resolved_at,
            u.name, a.name
        FROM incidents i
        LEFT JOIN users u ON i.created_by = u.id
        LEFT JOIN users a ON i.assigned_to = a.id
        ORDER BY i.id
    """)
 
    incidents = [Incident.from_joined_row(row) for row in cursor.fetchall()]
    conn.close()
    return incidents
 
 
def get_incident_by_id(incident_id):
    """Return a single Incident (with names resolved) or None if not found."""
    conn = get_connection()
    cursor = conn.cursor()
 
    cursor.execute("""
        SELECT
            i.id, i.title, i.description, i.priority, i.status,
            i.created_by, i.assigned_to, i.created_at, i.resolved_at,
            u.name, a.name
        FROM incidents i
        LEFT JOIN users u ON i.created_by = u.id
        LEFT JOIN users a ON i.assigned_to = a.id
        WHERE i.id = ?
    """, (incident_id,))
 
    row = cursor.fetchone()
    conn.close()
    return Incident.from_joined_row(row)
 
 
def update_incident_status(incident_id, new_status):
    conn = get_connection()
    cursor = conn.cursor()
 
    resolved_at = _now() if new_status in ("Resolved", "Closed") else None
 
    cursor.execute(
        """
        UPDATE incidents
        SET status = ?, resolved_at = COALESCE(?, resolved_at)
        WHERE id = ?
        """,
        (new_status, resolved_at, incident_id)
    )
 
    conn.commit()
    updated = cursor.rowcount > 0
    conn.close()
 
    if updated:
        print("Incident status updated successfully.")
    else:
        print(f"No incident found with id {incident_id}.")
    return updated
 
 
# ---------------------------------------------------------------------------
# Comments
# ---------------------------------------------------------------------------
 
def add_comment(incident_id, user_id, comment_text):
    """Add a comment to an incident. Returns the new comment's id, or None
    if the incident doesn't exist."""
    conn = get_connection()
    cursor = conn.cursor()
 
    cursor.execute("SELECT id FROM incidents WHERE id = ?", (incident_id,))
    if cursor.fetchone() is None:
        conn.close()
        print(f"Cannot add comment: incident {incident_id} does not exist.")
        return None
 
    cursor.execute(
        """
        INSERT INTO comments (incident_id, user_id, comment, created_at)
        VALUES (?, ?, ?, ?)
        """,
        (incident_id, user_id, comment_text, _now())
    )
 
    conn.commit()
    new_id = cursor.lastrowid
    conn.close()
 
    print("Comment added successfully.")
    return new_id
 
 
def get_comments_for_incident(incident_id):
    """Return all comments for an incident, oldest first, with commenter names."""
    conn = get_connection()
    cursor = conn.cursor()
 
    cursor.execute("""
        SELECT c.id, c.incident_id, c.user_id, c.comment, c.created_at, u.name
        FROM comments c
        LEFT JOIN users u ON c.user_id = u.id
        WHERE c.incident_id = ?
        ORDER BY c.created_at
    """, (incident_id,))
 
    comments = [Comment.from_joined_row(row) for row in cursor.fetchall()]
    conn.close()
    return comments
 
 
def delete_comment(comment_id):
    conn = get_connection()
    cursor = conn.cursor()
 
    cursor.execute("DELETE FROM comments WHERE id = ?", (comment_id,))
 
    conn.commit()
    deleted = cursor.rowcount > 0
    conn.close()
 
    if deleted:
        print("Comment deleted successfully.")
    else:
        print(f"No comment found with id {comment_id}.")
    return deleted

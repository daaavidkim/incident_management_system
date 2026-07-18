from dataclasses import dataclass
from typing import Optional
 
 
VALID_ROLES = {"Admin", "Engineer", "Viewer"}
VALID_PRIORITIES = {"Low", "Medium", "High", "Critical"}
VALID_STATUSES = {"Open", "In Progress", "Resolved", "Closed"}
 
 
@dataclass
class User:
    id: Optional[int]
    name: str
    role: str
 
    @classmethod
    def from_row(cls, row):
        """Build a User from a sqlite3 row: (id, name, role)."""
        if row is None:
            return None
        return cls(id=row[0], name=row[1], role=row[2])
 
 
@dataclass
class Incident:
    id: Optional[int]
    title: str
    description: str
    priority: str
    status: str
    created_by: Optional[int]
    assigned_to: Optional[int]
    created_at: str
    resolved_at: Optional[str] = None
    # Optional convenience fields for joined queries (not DB columns)
    created_by_name: Optional[str] = None
    assigned_to_name: Optional[str] = None
 
    @classmethod
    def from_row(cls, row):
        """Build an Incident from the base sqlite3 row (9 columns, matches
        the `incidents` table order in schema.sql)."""
        if row is None:
            return None
        return cls(
            id=row[0],
            title=row[1],
            description=row[2],
            priority=row[3],
            status=row[4],
            created_by=row[5],
            assigned_to=row[6],
            created_at=row[7],
            resolved_at=row[8],
        )
 
    @classmethod
    def from_joined_row(cls, row):
        """Build an Incident from a row that also includes creator/assignee
        names, e.g.:
        SELECT i.id, i.title, i.description, i.priority, i.status,
               i.created_by, i.assigned_to, i.created_at, i.resolved_at,
               u.name, a.name
        FROM incidents i
        LEFT JOIN users u ON i.created_by = u.id
        LEFT JOIN users a ON i.assigned_to = a.id
        """
        if row is None:
            return None
        incident = cls.from_row(row[:9])
        incident.created_by_name = row[9] if len(row) > 9 else None
        incident.assigned_to_name = row[10] if len(row) > 10 else None
        return incident
 
    def __str__(self):
        assignee = self.assigned_to_name or self.assigned_to or "Unassigned"
        return f"[{self.id}] {self.title} ({self.priority}/{self.status}) -> {assignee}"
 
 
@dataclass
class Comment:
    id: Optional[int]
    incident_id: int
    user_id: int
    comment: str
    created_at: str
    user_name: Optional[str] = None
 
    @classmethod
    def from_row(cls, row):
        """Build a Comment from the base sqlite3 row (5 columns, matches
        the `comments` table order in schema.sql)."""
        if row is None:
            return None
        return cls(
            id=row[0],
            incident_id=row[1],
            user_id=row[2],
            comment=row[3],
            created_at=row[4],
        )
 
    @classmethod
    def from_joined_row(cls, row):
        """Build a Comment from a row that also includes the commenter's name:
        SELECT c.id, c.incident_id, c.user_id, c.comment, c.created_at, u.name
        FROM comments c JOIN users u ON c.user_id = u.id
        """
        if row is None:
            return None
        comment = cls.from_row(row[:5])
        comment.user_name = row[5] if len(row) > 5 else None
        return comment
 
    def __str__(self):
        author = self.user_name or self.user_id
        return f"[{self.created_at}] {author}: {self.comment}"
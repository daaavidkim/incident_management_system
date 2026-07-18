from database import initialize_database
from models import VALID_PRIORITIES, VALID_STATUSES
from incident_service import (
    create_incident,
    view_incidents,
    get_incident_by_id,
    update_incident_status,
    add_comment,
    get_comments_for_incident,
)
from user_service import create_user, list_users, user_exists
 
 
MENU = """
=== Incident Management System ===
1) Create incident
2) View all incidents
3) View incident details (+ comments)
4) Update incident status
5) Add comment
6) Manage users
7) Exit
"""
 
 
def prompt(label):
    return input(f"{label}: ").strip()
 
 
def prompt_choice_from_set(label, valid_values):
    valid_values = sorted(valid_values)
    while True:
        value = prompt(f"{label} ({'/'.join(valid_values)})")
        if value in valid_values:
            return value
        print(f"Invalid value. Choose one of: {', '.join(valid_values)}")
 
 
def prompt_int(label):
    while True:
        value = prompt(label)
        if value.isdigit():
            return int(value)
        print("Please enter a whole number.")
 
 
def prompt_user_id(label):
    while True:
        user_id = prompt_int(label)
        if user_exists(user_id):
            return user_id
        print(f"No user with id {user_id}. Use 'Manage users' to see the list.")
 
 
def show_users():
    users = list_users()
    if not users:
        print("No users yet.")
        return
    for user in users:
        print(f"  [{user.id}] {user.name} ({user.role})")
 
 
# ---------------------------------------------------------------------------
# Menu actions
# ---------------------------------------------------------------------------
 
def action_create_incident():
    print("\n-- Create Incident --")
    title = prompt("Title")
    description = prompt("Description")
    priority = prompt_choice_from_set("Priority", VALID_PRIORITIES)
 
    print("Available users:")
    show_users()
    created_by = prompt_user_id("Created by (user id)")
    assigned_to = prompt_user_id("Assigned to (user id)")
 
    create_incident(title, description, priority, created_by, assigned_to)
 
 
def action_view_incidents():
    print("\n-- All Incidents --")
    incidents = view_incidents()
    if not incidents:
        print("No incidents yet.")
        return
    for incident in incidents:
        print(incident)
 
 
def action_view_incident_details():
    print("\n-- Incident Details --")
    incident_id = prompt_int("Incident id")
    incident = get_incident_by_id(incident_id)
    if incident is None:
        print(f"No incident found with id {incident_id}.")
        return
 
    print(incident)
    print(f"Description: {incident.description}")
    print(f"Created by:  {incident.created_by_name or incident.created_by}")
    print(f"Created at:  {incident.created_at}")
    if incident.resolved_at:
        print(f"Resolved at: {incident.resolved_at}")
 
    print("\nComments:")
    comments = get_comments_for_incident(incident_id)
    if not comments:
        print("  (none)")
    for comment in comments:
        print(f"  {comment}")
 
 
def action_update_status():
    print("\n-- Update Incident Status --")
    incident_id = prompt_int("Incident id")
    if get_incident_by_id(incident_id) is None:
        print(f"No incident found with id {incident_id}.")
        return
    new_status = prompt_choice_from_set("New status", VALID_STATUSES)
    update_incident_status(incident_id, new_status)
 
 
def action_add_comment():
    print("\n-- Add Comment --")
    incident_id = prompt_int("Incident id")
    if get_incident_by_id(incident_id) is None:
        print(f"No incident found with id {incident_id}.")
        return
    print("Available users:")
    show_users()
    user_id = prompt_user_id("Commenting as (user id)")
    text = prompt("Comment")
    add_comment(incident_id, user_id, text)
 
 
def action_manage_users():
    print("\n-- Users --")
    show_users()
    while prompt("Add a new user? (y/n)").lower() == "y":
        name = prompt("Name")
        role = prompt_choice_from_set("Role", {"Admin", "Engineer", "Viewer"})
        new_id = create_user(name, role)
        print(f"Created user [{new_id}] {name} ({role}).")
 
 
ACTIONS = {
    "1": action_create_incident,
    "2": action_view_incidents,
    "3": action_view_incident_details,
    "4": action_update_status,
    "5": action_add_comment,
    "6": action_manage_users,
}
 
 
def main():
    initialize_database()
 
    while True:
        print(MENU)
        choice = prompt("Choose an option")
 
        if choice == "7":
            print("Goodbye.")
            break
 
        action = ACTIONS.get(choice)
        if action is None:
            print("Invalid option, try again.")
            continue
 
        try:
            action()
        except Exception as e:
            print(f"Something went wrong: {e}")
 
 
if __name__ == "__main__":
    main()

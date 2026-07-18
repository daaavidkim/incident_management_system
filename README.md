# Incident Management System

A command-line incident tracking tool built with Python and SQL. Create incidents, assign them to members on your team, track status of incidents, and leave comments — all through the terminal.

## Features

- Create and track incidents
- Assign incidents to users and track who created them
- Comment on incidents
- See status of incidents

## Run it

```bash
git clone https://github.com/your-username/incident-management-system.git
cd incident-management-system
python3 main.py
```

## On Launch

```
=== Incident Management System ===
1) Create incident
2) View all incidents
3) View incident details (+ comments)
4) Update incident status
5) Add comment
6) Manage users
7) Exit
```

Start by adding users.

## Wipe Users, Incidents, Comments

```bash
del incident_system.db
python3 main.py
```

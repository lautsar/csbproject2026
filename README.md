# Cyber Security Base Project: To-Do App

This is a simple Django to-do application made for University of Helsinki course TKT20094 Cyber Security Base: MOOC.

It provides a very simple to-do app, where a user can view, create, modify and delete tasks, which are stored in a database.

It's main purpose is to demonstrate five different flaws from [OWASP top ten 2021 list](https://top10.owasp.org/2021/) and how to fix them. The flaws included are:
- A01 Broken Access Control
- A02 Cryptographic Failures
- A03 Injection
- A07 Identification and Authentication Failures
- A09 Security Logging and Monitoring Failures

The application is intentionally vulnerable.

# Requirements
- Python, Django, SQLite

## Installation
1. Clone (or download) the repository
```bash
git clone https://github.com/lautsar/csbproject2026.git
cd csbproject2026
```
Run subsequent commands from the directory containing 'manage.py'.

2. Create and activate a virtual environment
3. Install django
4. Migrate the database
```bash
python manage.py migrate
```
5. Start the application
```bash
python manage.py runserver
```
Open [http://127.0.0.1:8000/](http://127.0.0.1:8000/) to access the login page.

# CollabDocs Backend API

CollabDocs is a backend-only collaborative document platform built with **Django** and **Django REST Framework**.

It provides APIs for:

- creating workspaces
- adding collaborators
- creating and versioning documents
- threaded comments
- tagging documents
- audit logging

---

## Project Setup

### 1. Clone the repository

git clone <your-repository-url>
cd collabdocs

### 2. Create virtual environment

python -m venv venv

### 3. Activate virtual environment

- 3.a Windows

venv\Scripts\activate

- 3.b macOS/Linux

source venv/bin/activate

### 4. Install dependencies

pip install -r requirements.txt

### 5. Apply migrations

python manage.py makemigrations
python manage.py migrate

### 6. Run the server

python manage.py runserver

## Server runs at:

http://127.0.0.1:8000/

## Main Endpoints

### Users

| Method | Endpoint           |
| ------ | ------------------ |
| POST   | `/api/users/`      |
| GET    | `/api/users/<id>/` |

### Workspaces

| Method | Endpoint                        |
| ------ | ------------------------------- |
| POST   | `/api/workspaces/`              |
| GET    | `/api/workspaces/<id>/`         |
| POST   | `/api/workspaces/<id>/members/` |
| GET    | `/api/workspaces/<id>/members/` |
| GET    | `/api/workspaces/<id>/summary/` |

### Documents

| Method | Endpoint                        |
| ------ | ------------------------------- |
| POST   | `/api/documents/`               |
| PUT    | `/api/documents/<id>/`          |
| GET    | `/api/documents/`               |
| GET    | `/api/documents/<id>/versions/` |
| GET    | `/api/documents/<id>/stats/`    |
| POST   | `/api/documents/<id>/tags/`     |


### Comments

| Method | Endpoint         |
| ------ | ---------------- |
| POST   | `/api/comments/` |
| GET    | `/api/comments/` |

### Tags

| Method | Endpoint     |
| ------ | ------------ |
| POST   | `/api/tags/` |

### Audit Logs

| Method | Endpoint           |
| ------ | ------------------ |
| GET    | `/api/audit-logs/` |


Drive Link: 

https://drive.google.com/drive/u/0/folders/1c9OMUu7njiOmHYnlv-srBW5XDxLU_4V2
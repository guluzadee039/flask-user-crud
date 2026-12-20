\# Flask User CRUD REST API



A RESTful API built with Python Flask and SQLite for managing user records (Create, Read, Update, Delete) using a structured Git/GitHub branching workflow.



\## Features

\- Full CRUD operations on `/users` endpoints

\- Persistent storage with SQLite (`users.db`)

\- JSON request/response format with validation (`400 Bad Request`, `404 Not Found`)

\- Unique email constraint enforcement



\## Project Structure

\- `app.py` — Flask application, SQLite initialization, and CRUD routes

\- `requirements.txt` — Python dependencies

\- `.gitignore` — Excluded environment, cache, and database files

\- `README.md` — Setup and usage instructions



\## Setup \& Installation

1\. Clone the repository:



&#x20;   git clone https://github.com/guluzadee039/flask-user-crud.git

&#x20;   cd flask-user-crud



2\. Create and activate a virtual environment:



&#x20;   py -m venv venv

&#x20;   venv\\Scripts\\activate



3\. Install dependencies:



&#x20;   pip install -r requirements.txt



4\. Run the application:



&#x20;   python app.py



The API will be available at `http://127.0.0.1:5000`.



\## API Endpoints

| Method | Endpoint | Description | Status Codes |

| :--- | :--- | :--- | :--- |

| `POST` | `/users` | Create a new user | `201`, `400` |

| `GET` | `/users` | Retrieve all users | `200` |

| `GET` | `/users/<id>` | Retrieve a user by ID | `200`, `404` |

| `PUT` | `/users/<id>` | Update an existing user | `200`, `400`, `404` |

| `DELETE` | `/users/<id>` | Delete a user by ID | `200`, `404` |


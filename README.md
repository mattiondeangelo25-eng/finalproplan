# finalproplan

## Project description
The Community Library Book Tracker is a web application designed to help neighborhood libraries, school clubs, teachers,  organize and manage shared book collections. It addresses common problems such as misplaced books, forgotten return dates, and disorganized lending records by providing a centralized  platform.

## Planned Technology Stack
* **Frontend:** HTML, CSS, and JavaScript 
* **Backend:**  Python Flask 
* **Database:** SQLite
* **Deployment / Tools:**  Docker,Google Cloud Platform 

## Run locally

1. Create and activate a Python virtual environment.
2. Install dependencies with `pip install -r requirements.txt`.
3. Set `FLASK_SECRET_KEY` to a long, random value so sessions remain secure.
4. Start the app with `python app.py`, then open `http://localhost:5000`.

The app validates email addresses on the server, requires a password of at least
eight characters, stores only password hashes, and supports sign-in and sign-out.
Registered users can sign back in after signing out. User records are stored in
`instance/users.sqlite` by default; set `DATABASE_PATH` to use another database
file.

The main page provides a basic book inventory: add and display books, borrow an
available book, and return it after it is borrowed. The Docker image serves the
app with Gunicorn on port 5000.

Run the auth tests with `python -m unittest discover -s tests`.


## Status
AI helps with errors,suggestions,and code
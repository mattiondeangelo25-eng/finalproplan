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

Run the unit tests with `python -m unittest discover -s tests -v`. The suite
covers account creation, password hashing, sign-in after sign-out, invalid
credentials, and book add/borrow/return behavior.

## Continuous integration and deployment

GitHub Actions runs the unit tests on every push and pull request. A push to
`main` (including a merge) can deploy to Cloud Run only after the test job
passes. Before deployment, the workflow records the currently serving revision.
After deploying it verifies that the latest Cloud Run revision is ready. If the
deploy or readiness check fails and an earlier revision exists, the workflow
routes 100% of traffic back to that revision. On the first deployment there is
no earlier revision to restore, so a failed first release remains a failed
workflow and requires a corrected deployment.

Configure these GitHub repository settings before enabling deployment:

* Actions variable `GCP_PROJECT_ID`: the Google Cloud project ID.
* Actions variable `GCP_REGION`: the Cloud Run deployment region.
* Actions variable `GCP_CLOUD_RUN_SERVICE`: the Cloud Run service name.
* Actions secret `GCP_WORKLOAD_IDENTITY_PROVIDER`: the full Workload Identity
	Provider resource name.
* Actions secret `GCP_DEPLOY_SERVICE_ACCOUNT`: the deploy service account email.
* Actions secret `FLASK_SECRET_KEY`: a long, random Flask session secret.

Configure Google Cloud Workload Identity Federation to trust this repository's
GitHub Actions identity, restrict the trust condition to this repository and
the `main` branch, and grant the deploy service account permission to build with
Cloud Build, deploy to Cloud Run, inspect revisions, and update traffic for
rollback. Enable the Cloud Run, Cloud Build, and Artifact Registry APIs. The
GitHub identity also needs permission to impersonate the deploy service
account. Keep `FLASK_SECRET_KEY` in GitHub Actions secrets; do not put it in the
repository or in Actions variables.

`DATABASE_PATH` is optional and defaults to `instance/users.sqlite` for local
runs. Cloud Run provides `PORT` automatically. The deployment workflow sets
`FLASK_SECRET_KEY` from its GitHub Actions secret.

The app currently stores accounts and books in SQLite. Cloud Run's local
filesystem is not durable across instance replacement or deployments, so use a
persistent database before relying on deployed data.


## Status
AI helps with errors,suggestions,and code
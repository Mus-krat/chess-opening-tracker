# Chess Opening Tracker

A small Flask backend API for logging the chess openings you play and reviewing how you score with each one.

## Setup

These steps assume macOS with Python 3.12 and git installed.

Clone the repository and enter it:

```bash
git clone https://github.com/Mus-krat/chess-opening-tracker.git
cd chess-opening-tracker
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install the dependencies:

```bash
pip install -r requirements.txt
```

Copy the environment template to a local .env and fill in real values:

```bash
cp .env.example .env
```

Run the app (the application factory lives in the opening_tracker package):

```bash
flask --app opening_tracker run
```

## Environment variables

Configuration and secrets are read from a local .env file, which is gitignored. Copy .env.example to .env and set the values below. Never commit real secrets.

- JWT_SECRET: a long, random string used to sign and verify JSON Web Tokens for authentication. Supply it in your .env file (or export it in your shell). Do not reuse it across projects or share it.
- DATABASE_URL: the SQLAlchemy connection string for the database, for example sqlite:///dev.db for local development or a PostgreSQL URL in production. In development it falls back to sqlite:///dev.db when unset; testing and production require it to be set explicitly.

## Migrations and database

There are no models or migrations yet. Once the first SQLAlchemy model is added, this project will manage the schema with Flask-Migrate, which is already listed in requirements.txt and wired into the application factory.

When models exist, the workflow will be:

```bash
flask --app opening_tracker db migrate -m "describe the change"
flask --app opening_tracker db upgrade
```

db migrate generates a migration script from the model changes, and db upgrade applies it to the database named by DATABASE_URL.

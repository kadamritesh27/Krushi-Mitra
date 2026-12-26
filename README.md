# Krushi Sahayak – Smart Agriculture Web Portal

Beginner starter project using Python Flask and MySQL.

## Setup on Windows
1. Install Python 3 and VS Code.
2. Install MySQL Server and create database `krushi_sahayak`.
3. Open this folder in VS Code.
4. Open Terminal → New Terminal and run:
   `python -m venv .venv`
   `.venv\Scripts\activate`
   `pip install -r requirements.txt`
5. Copy `.env.example` to a new file named `.env`.
6. In `.env`, replace `YOUR_MYSQL_PASSWORD` with your MySQL root password.
7. Run `python app.py`.
8. Open `http://127.0.0.1:5000` in your browser.

The app creates its tables automatically when it starts. Do not share your `.env` file or database password.
Market rates are not live in this starter. Add only verified prices and label sample/demo data clearly.

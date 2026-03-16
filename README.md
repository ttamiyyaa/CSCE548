# COPYRIGHT Tamiya Shepherd
# CSCE 548 – Project

This project is a simple homework tracking system using:

- MySQL database
- Python Data Access Layer (DAL)
- FastAPI service
- Friendly HTML client

## How to Run

1. Create database:

mysql -u root -p < schema_and_seed_mysql.sql

2. Create virtual environment:

python3 -m venv venv
source venv/bin/activate

3. Install dependencies:

pip install -r requirements.txt

4. Create `.env` file with database credentials.

5. Start service:

python -m uvicorn service:app --reload --port 8000

6. Open browser:

http://127.0.0.1:8000/

## Screenshots

See `/screenshots` folder for proof of system tests.


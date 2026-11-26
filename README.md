# Weather Prediction System

Python serves the HTML, CSS, and JavaScript dashboard and calculates next-day predictions. MySQL stores manually submitted predictions. The dashboard includes synthetic demo data, a CSV upload, recent rainfall, and a model evaluation against a same-day baseline.

## Run on Windows

Install Python 3.11–3.14 and MySQL Server. Open PowerShell in this folder.

1. Run `schema.sql` as a database administrator (for example, open and execute it in MySQL Workbench).
2. As the administrator, create the application user. Replace the example password with your own. If the account already exists, use its existing credentials.

   ```sql
   CREATE USER 'weather_app'@'127.0.0.1' IDENTIFIED BY 'REPLACE_WITH_YOUR_PASSWORD';
   GRANT SELECT, INSERT ON weather_prediction.predictions TO 'weather_app'@'127.0.0.1';
   ```

3. With MySQL running, start the Python server in PowerShell.

   ```powershell
   python -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   $env:WEATHER_DB_PASSWORD = 'REPLACE_WITH_YOUR_PASSWORD'
   .\.venv\Scripts\python.exe server.py
   ```

4. Open http://127.0.0.1:8000/ in Chrome or Edge. Select **Predict tomorrow** to calculate and save a prediction. Reloading the dashboard preserves prediction history. Uploaded training data is held for the current page session.

Optional environment variables are WEATHER_DB_HOST, WEATHER_DB_PORT, WEATHER_DB_USER, WEATHER_DB_NAME, and WEATHER_PORT. The server listens on localhost for local development.

## CSV format

Use the header `date,temperature,humidity,rainfall` and 31 to 20,000 consecutive daily readings for a single location. Dates use YYYY-MM-DD. Values are mean temperature in °C, mean relative humidity in percent, and total rainfall in millimetres. Choose **Download sample CSV** for an example.

## Files

- `server.py` serves the website and prediction and history APIs.
- `schema.sql` creates the database and prediction table.
- `requirements.txt` lists the MySQL driver.
- `web/` contains the HTML, CSS, and JavaScript.

## Quick start and checks

On Windows, double-click start-server.cmd or run it from PowerShell. Leave the server window open and visit http://127.0.0.1:8000/. You can run predictions before configuring MySQL.

After configuring MySQL, run .\.venv\Scripts\python.exe check-mysql.py to verify database access. Upload data/synthetic-weather.csv to try CSV import.

Run the model and validation tests from this folder with python -B -m unittest discover -s tests.

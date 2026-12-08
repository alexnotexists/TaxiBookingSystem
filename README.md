# CityRide Taxi Booking

The app uses MySQL database `taxi`, matching the name in `taxi.sql`. It creates the database if needed, then creates its `users` and `bookings` tables at startup.

## Start the app

Install the connector:

```sh
python -m pip install -r requirements.txt
```

Set the MySQL connection values in your shell before launching:

```sh
export TAXI_DB_HOST=127.0.0.1
export TAXI_DB_PORT=3306
export TAXI_DB_USER=root
export TAXI_DB_PASSWORD=your_mysql_password
export TAXI_DB_NAME=taxi
python main.py
```

If MySQL rejects the configured login, the app asks for a username and password in a local dialog. Enter them there; the app keeps them only for that run.

The MySQL account needs permission to create the database and tables. If the database already exists, the app reuses it. At startup, the app adds any of these built-in accounts that are missing:

- Admin: `admin@taxi.com` / `admin123`
- Drivers: `driver1@taxi.com` or `driver2@taxi.com` / `driver123`

The registration form lets you choose **Customer** or **Driver**. A successful signup is committed to the MySQL `taxi.users` table. At sign-in, the application reads the account role from that table and opens the matching dashboard. Legacy accounts that store a plain-text password can sign in; the app upgrades the password to the current SHA-256 hash when the MySQL account has permission to update it. The built-in driver accounts are added individually when missing, even if the admin account already exists.

When a customer requests a ride, its status is `Pending`. Drivers see pending rides under **Available requests** and can accept one; accepted rides move to **My trips** with status `Assigned`. An administrator can also assign pending rides.

The existing SQLite file `taxi.db`, if present, is left untouched; its records are not automatically copied into MySQL.

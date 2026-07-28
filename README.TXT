 Hotel Booking Management System
BIT1034 Advanced Programming — Group Project

A web-based Hotel Booking Management System built with **Python** and **Streamlit**, connected to a **MySQL** database. Hotel staff can manage rooms, guests, and bookings, import data from CSV files, and view live analytics on a dashboard.



 Group Members

| Name | Student ID |
|---|---|
| [Student 1 Full Name] | [Student ID] |
| [Student 2 Full Name] | [Student ID] |
| [Student 3 Full Name] | [Student ID] |

Course: BIT1034 Advanced Programming
Lecturer: [Lecturer Name]
Submission Date: [Date]



 Project Files (What to Submit)

```
hotel-booking-system/
├── app.py                  <- Main file, run this to start the app
├── database.py             <- MySQL database connection and table setup
├── queries.py              <- All SQL queries (Create, Read, Update, Delete)
├── requirements.txt        <- List of Python libraries needed
│
└── app_pages/              <- Folder containing all 5 pages
    ├── dashboard.py        <- Charts and statistics
    ├── rooms.py            <- Manage rooms
    ├── guests.py           <- Manage guests + CSV import
    ├── bookings.py         <- Manage bookings
    └── reports.py          <- Reports and export
```

> You only need to submit these files. All other files (package.json, next.config.mjs, tsconfig.json etc.) are NOT needed.



 Requirements

Before running the system, make sure you have:

- Python 3.10 or newer — download from [python.org](https://www.python.org/downloads/)
- MySQL Server — download from [mysql.com](https://dev.mysql.com/downloads/installer/)
- VS Code — download from [code.visualstudio.com](https://code.visualstudio.com/)

---

 How to Run the System (Step by Step)

 Step 1 — Open the project in VS Code

1. Unzip the submitted folder
2. Open **VS Code**
3. Click **File** → **Open Folder**
4. Select the unzipped `hotel-booking-system` folder
5. Click **Select Folder**

---

 Step 2 — Open the Terminal inside VS Code

Press **Ctrl + `** (backtick key — top left of keyboard, above Tab)

A terminal will open at the bottom of VS Code.

---

 Step 3 — Install required Python libraries

Copy and paste this into the terminal, then press **Enter**:

```bash
pip install streamlit pandas plotly mysql-connector-python openpyxl
```

Wait for it to finish. You will see **"Successfully installed..."** when done.



 Step 4 — Create the MySQL database

1. Open **MySQL Workbench**
2. Connect to your local MySQL server
3. In the query box, type:
```sql
CREATE DATABASE hotel_booking;
```
4. Press the lightning bolt button to run it



 Step 5 — Enter your MySQL password in the code

1. In VS Code, open the file **`database.py`**
2. Find this line (around line 15):
```python
"password": os.getenv("DB_PASSWORD", ""),
```
3. Replace the empty `""` with your MySQL password:
```python
"password": os.getenv("DB_PASSWORD", "yourpassword"),
```
4. Save the file with **Ctrl + S**

> If you skip this step, the app will use SQLite automatically (a built-in database with no setup needed). This is fine for testing.



 Step 6 — Run the app

In the VS Code terminal, type this and press **Enter**:

```bash
python -m streamlit run app.py
```

Your browser will **open automatically** and show the Hotel Booking System at:

```
http://localhost:8501
```

 Step 7 — Stop the app

Press **Ctrl + C** in the VS Code terminal to stop the server.


System Features

| Page | What You Can Do |
|---|---|
| **Dashboard** | View total rooms, guests, bookings, revenue, and live charts |
| **Rooms** | Add new rooms, edit room details, delete rooms, filter by status |
| **Guests** | Add guests, edit guest info, delete guests, search by name or email |
| **Bookings** | Create bookings, update check-in/out, cancel bookings, update payment |
| **Import CSV** | Upload a CSV file to add multiple guest records at once |
| **Reports** | View revenue by room type, occupancy rate, and export data to CSV |



 CSV Import Format

To bulk-import guests, your CSV file must use these exact column names:

```
full_name, email, phone, id_number, nationality, address
```

Example CSV file:

```csv
full_name,email,phone,id_number,nationality,address
John Doe,john@email.com,+60123456789,A12345678,Malaysian,Kuala Lumpur
Jane Smith,jane@email.com,+60198765432,B98765432,Singaporean,Singapore
```

Go to **Guests page** → click **Import CSV** tab → upload your file.



Troubleshooting

| Problem | Fix |
|---|---|
| `ModuleNotFoundError: No module named 'streamlit'` | Run: `pip install streamlit pandas plotly mysql-connector-python openpyxl` |
| `Access denied for user 'root'` | Open `database.py` and update your MySQL password |
| Browser does not open automatically | Manually open `http://localhost:8501` in your browser |
| `Port 8501 is already in use` | Run: `python -m streamlit run app.py --server.port 8502` |
| App runs but shows no data | Click any page — demo data is added automatically on first run |



GitHub Repository

Link: https://github.com/[yourusername]/hotel-booking-system



 Screenshots

> See the `/screenshots` folder included in the submission, or refer to the Final Report PDF.



 How the System Works (Summary)

1. `app.py` starts the app and loads the sidebar navigation
2. `database.py` connects to MySQL and automatically creates the 3 tables (`rooms`, `guests`, `bookings`) if they do not exist
3. `queries.py` contains all the SQL statements used across the app
4. Each file in `app_pages/` is one page of the system
5. All data is stored in MySQL and retrieved live when you navigate between pages
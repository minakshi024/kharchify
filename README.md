#  Kharchify – Personal Expense Tracker & Budget Manager

**Spend smart. Stay un-broke.**

Kharchify is a personal finance management application designed to help users track daily expenses, manage monthly budgets, monitor refunds, and analyse spending patterns.

Built using Python, Streamlit, Oracle SQL, PL/SQL, and Power BI, the project combines application development, database management, data cleaning, and business intelligence into one integrated solution.

##  Features

- **Expense Tracking:** Add, manage, and view daily transactions.
- **Category Management:** Organise expenses into different spending categories.
- **Budget Monitoring:** Set monthly budgets and monitor spending against limits.
- **Refund Management:** Handle refunds and calculate net spending accurately.
- **Data Validation:** Prevent invalid transactions through input validation.
- **Data Cleaning:** Identify and handle duplicate and inconsistent records.
- **Interactive Dashboard:** Visualise spending trends and financial summaries.
- **Database Integration:** Store and manage financial records using Oracle Database.
- **Business Intelligence:** Export structured data for Power BI analysis.

##  Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application development |
| Streamlit | Interactive web application |
| Pandas | Data manipulation and analysis |
| Plotly | Data visualisation |
| Oracle SQL | Database management |
| PL/SQL | Database-level budget validation |
| Power BI | Financial analytics and reporting |
| Git & GitHub | Version control |

##  Project Structure

```text
Kharchify/
│
├── app.py
├── check_tables.py
├── clean_data.py
├── export_powerbi.py
├── requirements.txt
├── README.md
│
├── data/
│
├── powerbi_exports/
│
├── sql/
│   └── schema.sql
│
├── src/
│   ├── __init__.py
│   ├── analysis.py
│   ├── database.py
│   ├── storage.py
│   └── validation.py
│
├── test_cleaned_data.py
├── test_connection.py
├── test_invalid_data.py
├── test_storage.py
└── test_validation.py
```

##  Installation & Setup

### 1. Clone the repository

```bash
git clone https://github.com/minakshi024/kharchify.git
```

### 2. Navigate to the project directory

```bash
cd kharchify
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure the database

- Set up an Oracle Database connection.
- Configure database credentials securely.
- Execute the SQL scripts provided in the `sql/` directory.
- Ensure the required database tables are available.

### 6. Run the application

```bash
streamlit run app.py
```

The application will open in your default browser.

##  Database & Analytics

Kharchify uses Oracle Database to manage expense and budget records.

Key database operations include:

- Expense insertion and retrieval.
- Transaction categorisation.
- Refund handling.
- Duplicate record management.
- Monthly budget monitoring.
- PL/SQL-based budget validation.

The application also exports structured datasets for Power BI to support financial reporting and spending analysis.

##  Testing

The project includes Python test files covering:

- Database connectivity.
- Data cleaning.
- Invalid transaction handling.
- Storage functionality.
- Input validation.

##  Future Improvements

- User authentication and personalised accounts.
- Automated monthly financial reports.
- Advanced spending predictions.
- Financial goal tracking.
- Cloud deployment.
- Enhanced financial insights using machine learning.

##  Author

Minakshi Singh

B.Tech – Computer Science & Engineering
ABES Engineering College

GitHub: [@minakshi024](https://github.com/minakshi024)

---

⭐ If you find this project interesting, consider giving the repository a star!

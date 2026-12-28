# Employee Management & HR Portal

A full-stack Employee Management & HR Portal developed using **Python, Flask, MySQL, HTML, CSS, Bootstrap 5 and JavaScript**.

This application provides a centralized platform for managing employee records, departments, attendance and leave requests through a responsive web-based dashboard.

## Key Features

- **Dashboard:** Displays employee statistics and management analytics.
- **Employee Management:** Add, view, update and delete employee records.
- **Department Management:** Create, update and manage departments.
- **Attendance Management:** Record, view and manage employee attendance.
- **Leave Management:** Apply for leave, update requests, and approve or reject applications.
- **Authentication:** Secure login and logout functionality.
- **Role-Based Access Control:** Separate permissions for Admin and Employee users.
- **Security:** Password hashing, CSRF protection and environment-based configuration.
- **Error Handling:** Custom 403, 404 and 500 error pages.
- **Automated Testing:** Comprehensive test suite covering application routes and database models.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| MySQL | Relational database |
| HTML5 | Page structure |
| CSS3 | Styling |
| Bootstrap 5 | Responsive UI |
| JavaScript | Frontend interactions |
| Flask-Login | User authentication |
| Flask-WTF | CSRF protection |
| Pytest | Automated testing |
| Git & GitHub | Version control |

## Project Structure

```text
EmployeeManagementSystem/
├── app/
│   ├── models/
│   ├── routes/
│   ├── templates/
│   ├── __init__.py
│   ├── config.py
│   └── extensions.py
├── database/
│   └── schema.sql
├── tests/
├── screenshots/
├── .gitignore
├── requirements.txt
├── pytest.ini
├── run.py
├── create_admin.py
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Dinesh-Karthik2005/EmployeeManagementSystem.git
cd EmployeeManagementSystem
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure MySQL

Create the database and tables using the SQL file:

```text
database/schema.sql
```

### 6. Configure environment variables

Create a `.env` file in the project root:

```env
SECRET_KEY=your_secret_key
MYSQL_HOST=localhost
MYSQL_USER=your_mysql_username
MYSQL_PASSWORD=your_mysql_password
MYSQL_DATABASE=employee_management
```

Use your own database credentials. Never upload your `.env` file to GitHub.

### 7. Create an administrator account

```bash
python create_admin.py
```

### 8. Run the application

```bash
python run.py
```

Open the application in your browser:

```text
http://127.0.0.1:5000
```

## Automated Testing

The project includes automated tests for application routes, authentication, employee management, departments, attendance and leave management.

Run the complete test suite:

```bash
python -m pytest -v
```

Run tests with code coverage:

```bash
pip install pytest-cov
python -m pytest --cov=app --cov-report=term-missing -v
```

### Testing Results

| Metric | Result |
|---|---:|
| Total automated tests | 162 |
| Passed tests | 162 |
| Failed tests | 0 |
| Code coverage | 96% |

## Security

- Passwords are stored using secure password hashing.
- Database credentials are managed through environment variables.
- CSRF protection is enabled for form submissions.
- Role-based access controls protect administrative operations.
- Sensitive configuration files are excluded from version control.

## Screenshots

### Dashboard - View 1

![Dashboard 1](screenshots/dashboard1.png)

### Dashboard - View 2

![Dashboard 2](screenshots/dashboard2.png)

## Project Status

**Completed portfolio project.**

Developed to demonstrate practical skills in Python backend development, Flask application architecture, MySQL database integration, authentication, CRUD operations, role-based access control and automated testing.

## Author

**Dinesh Karthik**

[GitHub Repository](https://github.com/Dinesh-Karthik2005/EmployeeManagementSystem)

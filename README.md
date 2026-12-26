# Employee Management & HR Portal

A full-stack Employee Management and HR Portal built using Python, Flask, MySQL, HTML, CSS, Bootstrap and JavaScript.

This application helps administrators manage employee records, departments, attendance and leave requests through a web-based dashboard.

## Features

- **Dashboard:** Employee statistics and management analytics.
- **Employee Management:** Add, view, edit and delete employee records.
- **Department Management:** Manage departments and employee distribution.
- **Attendance Management:** Record and manage employee attendance.
- **Leave Management:** Apply, update, approve and reject leave requests.
- **Authentication:** Secure login and logout functionality.
- **Role-Based Access Control:** Separate Admin and Employee permissions.
- **Security:** Password hashing, CSRF protection and environment-based configuration.
- **Error Handling:** Custom 403, 404 and 500 error pages.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| Flask | Web framework |
| MySQL | Database |
| HTML5 | Page structure |
| CSS3 | Styling |
| Bootstrap 5 | Responsive UI |
| JavaScript | Frontend interactions |
| Flask-Login | Authentication |
| Flask-WTF | CSRF protection |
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
├── .gitignore
├── requirements.txt
├── run.py
├── create_admin.py
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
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

Create the MySQL database and tables using:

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

Use your own database credentials. Never upload `.env` to GitHub.

### 7. Create an administrator account

```bash
python create_admin.py
```

### 8. Run the application

```bash
python run.py
```

Open your browser:

```text
http://127.0.0.1:5000
```

## Security

- Passwords are stored using secure password hashing.
- Database credentials are loaded from environment variables.
- CSRF protection is enabled for form submissions.
- Role-based access controls restrict administrative operations.
- Sensitive configuration files are excluded from version control.

## Project Status

Developed as a portfolio project to demonstrate Python backend development, database integration, authentication, CRUD operations and full-stack web application development.

## Author

**Python Backend Development Portfolio Project**

## Screenshots

### Dashboard - View 1

![Dashboard 1](screenshots/dashboard1.png)

### Dashboard - View 2

![Dashboard 2](screenshots/dashboard2.png)
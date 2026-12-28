
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.exceptions import HTTPException
from datetime import datetime
import re

from flask_login import login_user, logout_user, current_user

from app.config import Config
from app.extensions import login_manager, csrf, limiter
from app.models.user import get_user_by_id, get_user_by_username

from app.models.employee import (
    add_employee,
    get_all_employees,
    get_employee_by_id,
    update_employee,
    delete_employee,
    get_employee_count,
    get_department_count,
    get_pending_leave_count
)

from app.models.department import (
    add_department,
    get_all_departments,
    get_department_by_id,
    update_department,
    delete_department,
    get_employee_distribution
)

from app.models.attendance import (
    mark_attendance,
    get_all_attendance,
    get_attendance_by_id,
    update_attendance,
    delete_attendance,
    get_attendance_summary
)

from app.models.leave import (
    add_leave_request,
    get_all_leave_requests,
    get_leave_request_by_id,
    update_leave_request,
    update_leave_status,
    delete_leave_request,
    get_leave_summary
)


def create_app():

    app = Flask(__name__)
    app.config.from_object(Config)

    # CSRF PROTECTION
    csrf.init_app(app)

    # RATE LIMITING CONFIGURATION
    limiter.init_app(app)

    # FLASK LOGIN CONFIGURATION
    login_manager.init_app(app)
    login_manager.login_view = "login"

    @login_manager.user_loader
    def load_user(user_id):
        return get_user_by_id(user_id)

    # ADMIN-ONLY ROUTES
    admin_only_endpoints = {
        "add_new_employee",
        "edit_employee",
        "remove_employee",
        "departments",
        "add_department_route",
        "edit_department_route",
        "delete_department_route",
        "attendance",
        "mark_attendance_route",
        "edit_attendance_route",
        "delete_attendance_route",
        "leaves",
        "add_leave_route",
        "edit_leave_route",
        "update_leave_status_route",
        "delete_leave_route"
    }

    # LOGIN AND ROLE PROTECTION
    @app.before_request
    def require_login():

        if request.endpoint in ("login", "static"):
            return

        if not current_user.is_authenticated:
            return redirect(url_for("login"))

        if request.endpoint in admin_only_endpoints:
            if current_user.role != "Admin":
                return render_template("errors/403.html"), 403

    # GLOBAL ERROR HANDLERS
    @app.errorhandler(403)
    def forbidden_error(error):
        return render_template("errors/403.html"), 403

    @app.errorhandler(404)
    def not_found_error(error):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def internal_server_error(error):
        app.logger.error("Internal server error: %s", error)
        return render_template("errors/500.html"), 500

    @app.errorhandler(Exception)
    def handle_unexpected_error(error):

        if isinstance(error, HTTPException):
            return error

        app.logger.exception("Unexpected application error")

        return (
            "Something went wrong. Please try again later.",
            500
        )

    # EMPLOYEE DATA VALIDATION
    def validate_employee_form():

        first_name = request.form.get("first_name", "").strip()
        last_name = request.form.get("last_name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        job_title = request.form.get("job_title", "").strip()

        department_value = request.form.get("department_id", "")
        joining_date_value = request.form.get("joining_date", "")
        salary_value = request.form.get("salary", "")

        if not all([
            first_name,
            last_name,
            email,
            job_title,
            department_value,
            joining_date_value,
            salary_value
        ]):
            raise ValueError("Please fill in all required fields.")

        name_pattern = r"^[A-Za-z ]{2,100}$"

        if not re.fullmatch(name_pattern, first_name):
            raise ValueError("First name must contain 2-100 letters.")

        if not re.fullmatch(name_pattern, last_name):
            raise ValueError("Last name must contain 2-100 letters.")

        email_pattern = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if len(email) > 150 or not re.fullmatch(email_pattern, email):
            raise ValueError("Please enter a valid email address.")

        if phone and not re.fullmatch(r"[0-9]{10}", phone):
            raise ValueError("Phone number must contain exactly 10 digits.")

        if len(job_title) > 100:
            raise ValueError("Job title cannot exceed 100 characters.")

        try:
            department_id = int(department_value)
        except (ValueError, TypeError):
            raise ValueError("Please select a valid department.")

        department_list = get_all_departments()

        valid_department_ids = [
            department[0] for department in department_list
        ]

        if department_id not in valid_department_ids:
            raise ValueError("Selected department does not exist.")

        try:
            joining_date = datetime.strptime(
                joining_date_value, "%Y-%m-%d"
            ).date()
        except ValueError:
            raise ValueError("Please enter a valid joining date.")

        try:
            salary = float(salary_value)
        except (ValueError, TypeError):
            raise ValueError("Please enter a valid salary.")

        if not 0 <= salary <= 99999999.99:
            raise ValueError("Please enter a valid salary.")

        return (
            first_name,
            last_name,
            email,
            phone,
            job_title,
            department_id,
            joining_date,
            salary
        )

    # LOGIN
    @app.route("/login", methods=["GET", "POST"])
    @limiter.limit("5 per minute")
    def login():

        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))

        if request.method == "POST":

            username = request.form.get("username", "").strip()
            password = request.form.get("password", "")

            try:
                user = get_user_by_username(username)
            except Exception:
                app.logger.exception("Login database error")
                return render_template(
                    "auth/login.html",
                    error="Login is temporarily unavailable. Please try again."
                ), 503

            if user and user.verify_password(password):

                # Clear old session data before authentication
                session.clear()

                # Enable the configured 30-minute session lifetime
                session.permanent = True

                login_user(user)

                return redirect(url_for("dashboard"))

            return render_template(
                "auth/login.html",
                error="Invalid username or password."
            )

        return render_template("auth/login.html")

    # LOGOUT
    @app.route("/logout", methods=["POST"])
    def logout():

        logout_user()
        session.clear()

        return redirect(url_for("login"))

    # DASHBOARD
    @app.route("/")
    def dashboard():

        total_employees = get_employee_count()
        total_departments = get_department_count()
        total_pending_leaves = get_pending_leave_count()

        employee_distribution = get_employee_distribution()
        attendance_summary = get_attendance_summary()
        leave_summary = get_leave_summary()

        return render_template(
            "dashboard.html",
            total_employees=total_employees,
            total_departments=total_departments,
            total_pending_leaves=total_pending_leaves,
            employee_distribution=employee_distribution,
            attendance_summary=attendance_summary,
            leave_summary=leave_summary
        )

    # EMPLOYEE DIRECTORY
    @app.route("/employees")
    def employees():

        employee_list = get_all_employees()

        return render_template(
            "employees/list.html",
            employees=employee_list
        )

    # ADD EMPLOYEE
    @app.route("/employees/add", methods=["GET", "POST"])
    def add_new_employee():

        department_list = get_all_departments()

        if request.method == "POST":

            try:
                employee_data = validate_employee_form()
                add_employee(*employee_data)

                return redirect(url_for("employees"))

            except ValueError as error:
                error_message = str(error)

            except Exception:
                app.logger.exception("Error while adding employee")
                error_message = (
                    "Unable to add employee right now. "
                    "Please check the details and try again."
                )

            return render_template(
                "employees/add.html",
                departments=department_list,
                error=error_message
            )

        return render_template(
            "employees/add.html",
            departments=department_list
        )

    # EDIT EMPLOYEE
    @app.route("/employees/<int:employee_id>/edit", methods=["GET", "POST"])
    def edit_employee(employee_id):

        employee = get_employee_by_id(employee_id)

        if employee is None:
            return "Employee not found.", 404

        department_list = get_all_departments()

        if request.method == "POST":

            try:
                employee_data = validate_employee_form()

                update_employee(
                    employee_id,
                    *employee_data
                )

                return redirect(url_for("employees"))

            except ValueError as error:
                error_message = str(error)

            except Exception:
                app.logger.exception("Error while updating employee")
                error_message = (
                    "Unable to update employee right now. "
                    "Please try again."
                )

            return render_template(
                "employees/edit.html",
                employee=employee,
                departments=department_list,
                error=error_message
            )

        return render_template(
            "employees/edit.html",
            employee=employee,
            departments=department_list
        )

    # DELETE EMPLOYEE
    @app.route("/employees/<int:employee_id>/delete", methods=["POST"])
    def remove_employee(employee_id):

        try:
            delete_employee(employee_id)
        except Exception:
            app.logger.exception("Error while deleting employee")
            return (
                "Unable to delete employee. "
                "Please check whether related records exist.",
                400
            )

        return redirect(url_for("employees"))

    # DEPARTMENT DIRECTORY
    @app.route("/departments")
    def departments():

        department_list = get_all_departments()

        return render_template(
            "departments/list.html",
            departments=department_list
        )

    # ADD DEPARTMENT
    @app.route("/departments/add", methods=["GET", "POST"])
    def add_department_route():

        if request.method == "POST":

            try:
                department_name = request.form.get(
                    "department_name", ""
                ).strip()

                if not department_name:
                    raise ValueError("Department name is required.")

                if len(department_name) > 100:
                    raise ValueError(
                        "Department name cannot exceed 100 characters."
                    )

                add_department(department_name)

                return redirect(url_for("departments"))

            except ValueError as error:
                error_message = str(error)

            except Exception:
                app.logger.exception("Error while adding department")
                error_message = (
                    "Unable to add department. "
                    "Please try again."
                )

            return render_template(
                "departments/add.html",
                error=error_message
            )

        return render_template("departments/add.html")

    # EDIT DEPARTMENT
    @app.route("/departments/<int:department_id>/edit", methods=["GET", "POST"])
    def edit_department_route(department_id):

        department = get_department_by_id(department_id)

        if department is None:
            return "Department not found.", 404

        if request.method == "POST":

            try:
                department_name = request.form.get(
                    "department_name", ""
                ).strip()

                if not department_name:
                    raise ValueError("Department name is required.")

                if len(department_name) > 100:
                    raise ValueError(
                        "Department name cannot exceed 100 characters."
                    )

                update_department(department_id, department_name)

                return redirect(url_for("departments"))

            except ValueError as error:
                error_message = str(error)

            except Exception:
                app.logger.exception("Error while updating department")
                error_message = (
                    "Unable to update department. "
                    "Please try again."
                )

            return render_template(
                "departments/edit.html",
                department=department,
                error=error_message
            )

        return render_template(
            "departments/edit.html",
            department=department
        )

    # DELETE DEPARTMENT
    @app.route("/departments/<int:department_id>/delete", methods=["POST"])
    def delete_department_route(department_id):

        try:
            delete_department(department_id)

            return redirect(url_for("departments"))

        except Exception:
            app.logger.exception("Error while deleting department")

            department_list = get_all_departments()

            return render_template(
                "departments/list.html",
                departments=department_list,
                error=(
                    "Cannot delete this department. "
                    "It may be assigned to employees."
                )
            )

    # ATTENDANCE DIRECTORY
    @app.route("/attendance")
    def attendance():

        attendance_records = get_all_attendance()

        return render_template(
            "attendance/list.html",
            attendance_records=attendance_records
        )

    # MARK ATTENDANCE
    @app.route("/attendance/mark", methods=["GET", "POST"])
    def mark_attendance_route():

        employee_list = get_all_employees()

        if request.method == "POST":

            try:
                employee_id = int(request.form.get("employee_id", ""))

                attendance_date_value = request.form.get(
                    "attendance_date", ""
                )

                check_in = request.form.get("check_in") or None
                check_out = request.form.get("check_out") or None
                status = request.form.get("status", "")

                if employee_id not in [
                    employee["employee_id"] for employee in employee_list
                ]:
                    raise ValueError("Please select a valid employee.")

                if not attendance_date_value:
                    raise ValueError("Please select an attendance date.")

                try:
                    attendance_date = datetime.strptime(
                        attendance_date_value, "%Y-%m-%d"
                    ).date()
                except ValueError:
                    raise ValueError("Please enter a valid attendance date.")

                if status not in ["Present", "Absent", "Late", "Half Day"]:
                    raise ValueError("Please select a valid attendance status.")

                mark_attendance(
                    employee_id,
                    attendance_date,
                    check_in,
                    check_out,
                    status
                )

                return redirect(url_for("attendance"))

            except ValueError as error:
                error_message = str(error)

            except Exception:
                app.logger.exception("Error while marking attendance")
                error_message = (
                    "Unable to mark attendance. Please try again."
                )

            return render_template(
                "attendance/mark.html",
                employees=employee_list,
                error=error_message
            )

        return render_template(
            "attendance/mark.html",
            employees=employee_list
        )

    # EDIT ATTENDANCE
    @app.route("/attendance/<int:attendance_id>/edit", methods=["GET", "POST"])
    def edit_attendance_route(attendance_id):

        attendance_record = get_attendance_by_id(attendance_id)

        if attendance_record is None:
            return "Attendance record not found.", 404

        if request.method == "POST":

            try:
                check_in = request.form.get("check_in") or None
                check_out = request.form.get("check_out") or None
                status = request.form.get("status", "")

                if status not in ["Present", "Absent", "Late", "Half Day"]:
                    raise ValueError("Please select a valid attendance status.")

                update_attendance(
                    attendance_id,
                    check_in,
                    check_out,
                    status
                )

                return redirect(url_for("attendance"))

            except ValueError as error:
                error_message = str(error)

            except Exception:
                app.logger.exception("Error while updating attendance")
                error_message = (
                    "Unable to update attendance. Please try again."
                )

            return render_template(
                "attendance/edit.html",
                attendance=attendance_record,
                error=error_message
            )

        return render_template(
            "attendance/edit.html",
            attendance=attendance_record
        )

    # DELETE ATTENDANCE
    @app.route("/attendance/<int:attendance_id>/delete", methods=["POST"])
    def delete_attendance_route(attendance_id):

        try:
            delete_attendance(attendance_id)
        except Exception:
            app.logger.exception("Error while deleting attendance")
            return "Unable to delete attendance. Please try again.", 400

        return redirect(url_for("attendance"))

    # LEAVE REQUEST DIRECTORY
    @app.route("/leaves")
    def leaves():

        leave_requests = get_all_leave_requests()

        return render_template(
            "leaves/list.html",
            leave_requests=leave_requests
        )

    # APPLY FOR LEAVE
    @app.route("/leaves/add", methods=["GET", "POST"])
    def add_leave_route():

        employee_list = get_all_employees()

        if request.method == "POST":

            try:
                employee_id = int(request.form.get("employee_id", ""))

                start_date_value = request.form.get("start_date", "")
                end_date_value = request.form.get("end_date", "")
                reason = request.form.get("reason", "").strip()

                if employee_id not in [
                    employee["employee_id"] for employee in employee_list
                ]:
                    raise ValueError("Please select a valid employee.")

                if not start_date_value or not end_date_value:
                    raise ValueError("Please select both leave dates.")

                try:
                    start_date = datetime.strptime(
                        start_date_value, "%Y-%m-%d"
                    ).date()

                    end_date = datetime.strptime(
                        end_date_value, "%Y-%m-%d"
                    ).date()
                except ValueError:
                    raise ValueError("Please enter valid leave dates.")

                if end_date < start_date:
                    raise ValueError("End date cannot be before start date.")

                if not reason:
                    raise ValueError("Please enter a reason for leave.")

                add_leave_request(
                    employee_id,
                    start_date,
                    end_date,
                    reason
                )

                return redirect(url_for("leaves"))

            except ValueError as error:
                error_message = str(error)

            except Exception:
                app.logger.exception("Error while applying for leave")
                error_message = (
                    "Unable to submit leave request. Please try again."
                )

            return render_template(
                "leaves/add.html",
                employees=employee_list,
                error=error_message
            )

        return render_template(
            "leaves/add.html",
            employees=employee_list
        )

    # EDIT LEAVE REQUEST
    @app.route("/leaves/<int:leave_id>/edit", methods=["GET", "POST"])
    def edit_leave_route(leave_id):

        leave = get_leave_request_by_id(leave_id)

        if leave is None:
            return "Leave request not found.", 404

        if request.method == "POST":

            try:
                start_date_value = request.form.get("start_date", "")
                end_date_value = request.form.get("end_date", "")
                reason = request.form.get("reason", "").strip()

                if not start_date_value or not end_date_value:
                    raise ValueError("Please select both leave dates.")

                try:
                    start_date = datetime.strptime(
                        start_date_value, "%Y-%m-%d"
                    ).date()

                    end_date = datetime.strptime(
                        end_date_value, "%Y-%m-%d"
                    ).date()
                except ValueError:
                    raise ValueError("Please enter valid leave dates.")

                if end_date < start_date:
                    raise ValueError("End date cannot be before start date.")

                if not reason:
                    raise ValueError("Please enter a reason for leave.")

                update_leave_request(
                    leave_id,
                    start_date,
                    end_date,
                    reason
                )

                return redirect(url_for("leaves"))

            except ValueError as error:
                error_message = str(error)

            except Exception:
                app.logger.exception("Error while updating leave request")
                error_message = (
                    "Unable to update leave request. Please try again."
                )

            return render_template(
                "leaves/edit.html",
                leave=leave,
                error=error_message
            )

        return render_template(
            "leaves/edit.html",
            leave=leave
        )

    # APPROVE OR REJECT LEAVE
    @app.route("/leaves/<int:leave_id>/status", methods=["POST"])
    def update_leave_status_route(leave_id):

        leave = get_leave_request_by_id(leave_id)

        if leave is None:
            return "Leave request not found.", 404

        status = request.form.get("status")

        if status not in ["Approved", "Rejected"]:
            return "Invalid leave status.", 400

        try:
            update_leave_status(leave_id, status)
        except Exception:
            app.logger.exception("Error while updating leave status")
            return "Unable to update leave status. Please try again.", 500

        return redirect(url_for("leaves"))

    # DELETE LEAVE REQUEST
    @app.route("/leaves/<int:leave_id>/delete", methods=["POST"])
    def delete_leave_route(leave_id):

        try:
            delete_leave_request(leave_id)
        except Exception:
            app.logger.exception("Error while deleting leave request")
            return "Unable to delete leave request. Please try again.", 400

        return redirect(url_for("leaves"))

    return app

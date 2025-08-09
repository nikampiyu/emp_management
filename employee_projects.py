from flask import Blueprint, render_template, request, redirect, url_for, flash
import mysql.connector

# Create a Blueprint for employee projects
employee_projects_bp = Blueprint('employee_projects', __name__)

# Configuration for MySQL connection
config = {
    'user': 'root',
    'password': 'mysql',
    'host': 'localhost',
    'database': 'employee_management',
}

# Helper function to get a database connection
def get_db_connection():
    return mysql.connector.connect(**config)

# Route to view employee-project assignments
@employee_projects_bp.route('/employee_projects')
def view_employee_projects():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Get all employees and their assigned projects
        query = """
        SELECT e.emp_id, e.first_name, e.last_name, p.project_name
        FROM Employees e
        LEFT JOIN EmployeeProjects ep ON e.emp_id = ep.emp_id
        LEFT JOIN Projects p ON ep.project_id = p.project_id
        """
        cursor.execute(query)
        assignments = cursor.fetchall()
    except mysql.connector.Error as err:
        flash(f"Error: {err}", "danger")
        assignments = []
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template('employee_projects.html', assignments=assignments)

# Route to assign an employee to a project
@employee_projects_bp.route('/assign_employee', methods=['POST'])
def assign_employee():
    emp_id = request.form['emp_id']
    project_id = request.form['project_id']

    if not emp_id or not project_id:
        flash("Employee ID and Project ID are required.", "danger")
        return redirect(url_for('employee_projects.view_employee_projects'))

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("INSERT INTO EmployeeProjects (emp_id, project_id) VALUES (%s, %s)", (emp_id, project_id))
        conn.commit()
        flash("Employee assigned to project successfully!", "success")
    except mysql.connector.Error as err:
        flash(f"Error: {err}", "danger")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return redirect(url_for('employee_projects.view_employee_projects'))

# Route to remove an employee from a project
@employee_projects_bp.route('/remove_assignment', methods=['POST'])
def remove_assignment():
    emp_id = request.form['emp_id']
    project_id = request.form['project_id']

    if not emp_id or not project_id:
        flash("Employee ID and Project ID are required.", "danger")
        return redirect(url_for('employee_projects.view_employee_projects'))

    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.execute("DELETE FROM EmployeeProjects WHERE emp_id = %s AND project_id = %s", (emp_id, project_id))
        conn.commit()
        flash("Assignment removed successfully!", "success")
    except mysql.connector.Error as err:
        flash(f"Error: {err}", "danger")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return redirect(url_for('employee_projects.view_employee_projects'))

@employee_projects_bp.route('/calculate_avg_salaries', methods=['GET'])
def calculate_avg_salaries():
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        cursor.callproc('calculate_avg_salary_by_dep')
        
        results = []
        for result in cursor.stored_results():
            results = result.fetchall()  # Store the fetched results directly
        
    except mysql.connector.Error as err:
        flash(f"Error: {err}", "danger")
        results = []
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return render_template('avg_salaries.html', results=results)


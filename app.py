from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from projects import projects_bp 
from employee_projects import employee_projects_bp

app = Flask(__name__)
app.secret_key = 'your_secret_key'  # Necessary for flash messages

# Register blueprints with URL prefixes
app.register_blueprint(projects_bp, url_prefix='/projects')
app.register_blueprint(employee_projects_bp, url_prefix='/employee_projects')

# Configuration for MySQL connection
db_config = {
    'host': "localhost",
    'user': "root",
    'password': "mysql",
    'database': "employee_management"
}

# Home Page
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/employees', methods=['GET'])
def view_employees():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    search_query = request.args.get('search')
    if search_query:
        cursor.execute("SELECT * FROM Employees WHERE first_name LIKE %s OR last_name LIKE %s", 
                       (f"%{search_query}%", f"%{search_query}%"))
    else:
        cursor.execute("SELECT * FROM Employees")
    
    employees = cursor.fetchall()
    cursor.close()
    conn.close()  # Close the connection after use
    return render_template('employees.html', employees=employees)

@app.route('/update_salaries', methods=['GET', 'POST'])
def update_salaries():
    if request.method == 'POST':
        dept_id = request.form['dept_id']
        increase = request.form['increase']
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.callproc('update_salaries_by_department', [dept_id, increase])
        conn.commit()
        cursor.close()
        conn.close()
        
        flash('Salaries updated successfully!', 'success')
        return redirect(url_for('view_employees'))
    return render_template('update_salaries.html')

@app.route('/admin_dashboard')
def admin_dashboard():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM Employees")
    total_employees = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM Departments")
    total_departments = cursor.fetchone()[0]

    cursor.execute("SELECT AVG(salary) FROM Employees WHERE salary IS NOT NULL")
    average_salary = cursor.fetchone()[0] or 0  # Default to 0 if None
    
    cursor.execute("SELECT * FROM EmployeeLog ORDER BY timestamp DESC LIMIT 10")
    employee_logs = cursor.fetchall()
    cursor.close()
    conn.close()  # Close the connection after use

    return render_template('admin_dashboard.html', 
                           total_employees=total_employees, 
                           total_departments=total_departments, 
                           average_salary=average_salary,
                           employee_logs=employee_logs)

# Add Employee
@app.route('/add_employee', methods=['GET', 'POST'])
def add_employee():
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form['phone']
        dept_id = request.form['dept_id']
        salary = request.form['salary']
        
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO Employees (first_name, last_name, email, phone, dept_id, salary) VALUES (%s, %s, %s, %s, %s, %s)",
                       (first_name, last_name, email, phone, dept_id, salary))
        conn.commit()
        cursor.close()
        conn.close()  # Close the connection after use
        flash('Employee added successfully!', 'success')  # Success message
        return redirect(url_for('view_employees'))
    return render_template('add_employee.html')

# Dashboard
@app.route('/dashboard')
def dashboard():
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute("SELECT d.dept_name, COUNT(e.emp_id) FROM Departments d LEFT JOIN Employees e ON d.dept_id = e.dept_id GROUP BY d.dept_name")
    data = cursor.fetchall()
    cursor.close()
    conn.close()  # Close the connection after use

    department_names = [row[0] for row in data]
    employee_counts = [row[1] for row in data]

    return render_template('dashboard.html', department_names=department_names, employee_counts=employee_counts, zip=zip)

@app.route('/update_employee/<int:id>', methods=['GET', 'POST'])
def update_employee(id):
    conn = mysql.connector.connect(**db_config)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM Employees WHERE emp_id = %s", (id,))
    employee = cursor.fetchone()
    
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        email = request.form['email']
        phone = request.form['phone']
        dept_id = request.form['dept_id']
        salary = request.form['salary']
        
        cursor.execute("UPDATE Employees SET first_name = %s, last_name = %s, email = %s, phone = %s, dept_id = %s, salary = %s WHERE emp_id = %s",
                       (first_name, last_name, email, phone, dept_id, salary, id))
        conn.commit()
        cursor.close()
        conn.close()  # Close the connection after use
        return redirect(url_for('view_employees'))
    
    cursor.close()
    conn.close()  # Close the connection after use
    return render_template('update_employee.html', employee=employee)

if __name__ == '__main__':
    app.run(debug=True)

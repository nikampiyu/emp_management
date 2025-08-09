from flask import Blueprint, render_template, request, redirect, url_for
import mysql.connector

# Create a Blueprint for projects
projects_bp = Blueprint('projects', __name__)

# Configuration for MySQL connection
config = {
    'user': 'root',
    'password': 'mysql',
    'host': 'localhost',
    'database': 'employee_management',
}

# Route to view projects
@projects_bp.route('/projects')
def view_projects():
    conn = mysql.connector.connect(**config)
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM Projects")
    projects = cursor.fetchall()
    
    cursor.close()
    conn.close()
    
    return render_template('projects.html', projects=projects)

# Route to add a new project
@projects_bp.route('/add_project', methods=['GET', 'POST'])
def add_project():
    if request.method == 'POST':
        project_name = request.form['project_name']
        budget = request.form['budget']
        
        conn = mysql.connector.connect(**config)
        cursor = conn.cursor()
        
        cursor.execute("INSERT INTO Projects (project_name, budget) VALUES (%s, %s)", (project_name, budget))
        conn.commit()
        
        cursor.close()
        conn.close()
        
        return redirect(url_for('projects.view_projects'))
    
    return render_template('add_project.html')

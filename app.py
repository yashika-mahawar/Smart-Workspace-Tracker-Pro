from flask import Flask, render_template, request, redirect, url_for
from flask_mysqldb import MySQL

app = Flask(__name__)

# CONFIGURATION FIXED FOR LINUX/UBUNTU
app.config['MYSQL_HOST'] = '127.0.0.1'  # Localhost se badal kar IP address kiya taaki socket error na aaye
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Yashika123' 
app.config['MYSQL_DB'] = 'WorkspaceDB'

mysql = MySQL(app)

# 1. Main Dashboard Route (Fetches Kanban stats, Tasks, Projects, and Users)
@app.route('/')
def dashboard():
    cur = mysql.connection.cursor()
    
    # Query 1: Fetch all tasks with Project name and Assignee username
    cur.execute("""
        SELECT t.task_id, t.title, t.status, p.project_name, u.username 
        FROM Tasks t
        JOIN Projects p ON t.project_id = p.project_id
        LEFT JOIN Users u ON t.user_id = u.user_id
    """)
    all_tasks = cur.fetchall()
    
    # Query 2: Fetch dropdown data for the New Task Form
    cur.execute("SELECT project_id, project_name FROM Projects")
    all_projects = cur.fetchall()
    
    cur.execute("SELECT user_id, username FROM Users")
    all_users = cur.fetchall()
    
    # Query 3: Analytical Aggregation
    cur.execute("SELECT status, COUNT(*) FROM Tasks GROUP BY status")
    stats_raw = cur.fetchall()
    stats = {status: count for status, count in stats_raw}
    
    # Default zeros if some statuses don't exist yet
    stats.setdefault('To-Do', 0)
    stats.setdefault('In-Progress', 0)
    stats.setdefault('Completed', 0)
    
    cur.close()
    return render_template('dashboard.html', tasks=all_tasks, stats=stats, projects=all_projects, users=all_users)

# 2. New Route: Add Task from Dashboard Form
@app.route('/add_task', methods=['POST'])
def add_task():
    title = request.form['title']
    project_id = request.form['project_id']
    user_id = request.form['user_id']
    
    cur = mysql.connection.cursor()
    # Naya task hamesha pehle 'To-Do' status mein jayega
    cur.execute("INSERT INTO Tasks (title, status, project_id, user_id) VALUES (%s, 'To-Do', %s, %s)", (title, project_id, user_id))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('dashboard'))

# 3. Route to Update Task Status (Move between columns)
@app.route('/update_status/<int:task_id>/<string:new_status>')
def update_status(task_id, new_status):
    cur = mysql.connection.cursor()
    cur.execute("UPDATE Tasks SET status = %s WHERE task_id = %s", (new_status, task_id))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('dashboard'))

# 4. New Route: Delete Task from Database
@app.route('/delete_task/<int:task_id>')
def delete_task(task_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM Tasks WHERE task_id = %s", [task_id])
    mysql.connection.commit()
    cur.close()
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    app.run(debug=True)
from flask import Flask, request, render_template, redirect, session
from db_config import get_database_connection

app = Flask(__name__)
app.secret_key = 'student_task_manager_secret_key'

# Dashboard Page
@app.route('/')
def dashboard():

    # Create database connection
    connection = get_database_connection()
    cursor = connection.cursor()

    # Total Students
    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    # Total Tasks
    cursor.execute("SELECT COUNT(*) FROM tasks")
    total_tasks = cursor.fetchone()[0]

    # Total Attendance Records
    cursor.execute("SELECT COUNT(*) FROM attendance")
    total_attendance = cursor.fetchone()[0]

    # Total Task Assignments
    cursor.execute("SELECT COUNT(*) FROM student_tasks")
    total_assignments = cursor.fetchone()[0]

    # Close cursor and connection
    cursor.close()
    connection.close()

    # Display Dashboard Page
    return render_template(
        'index.html',
        total_students=total_students,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments
    )
# Add Student Page
@app.route('/add_student/', methods=['GET', 'POST'])
def add_student():

    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_no = request.form['mobile_no']
        email = request.form['email']
        course_name = request.form['course_name']

        connection = get_database_connection()
        cursor = connection.cursor()

        query = """
            INSERT INTO students
            (first_name, last_name, gender, mobile_no, email, course_name, admission_date)
            VALUES (%s, %s, %s, %s, %s, %s, CURDATE())
        """

        values = (first_name, last_name, gender, mobile_no, email, course_name)

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/students')

    return render_template('add_student.html')


# All Students Page
@app.route('/students')
def students():

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM students"
    cursor.execute(query)

    student_list = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template('students.html', students=student_list)


# Edit Student Page
@app.route('/edit_student/<int:student_id>', methods=['GET', 'POST'])
def edit_student(student_id):

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_no = request.form['mobile_no']
        email = request.form['email']
        course_name = request.form['course_name']

        query = """
            UPDATE students
            SET
                first_name=%s,
                last_name=%s,
                gender=%s,
                mobile_no=%s,
                email=%s,
                course_name=%s
            WHERE student_id=%s
        """

        values = (
            first_name,
            last_name,
            gender,
            mobile_no,
            email,
            course_name,
            student_id
        )

        cursor.execute(query, values)
        connection.commit()

        cursor.close()
        connection.close()

        return redirect('/students')

    cursor.execute(
        "SELECT * FROM students WHERE student_id=%s",
        (student_id,)
    )

    student = cursor.fetchone()

    cursor.close()
    connection.close()

    return render_template('edit_student.html', student=student)

# Delete Student Page
@app.route('/delete_student/<int:student_id>')
def delete_student(student_id):

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor()

    # SQL query to delete student
    query = "DELETE FROM students WHERE student_id=%s"

    # Execute delete query
    cursor.execute(query, (student_id,))

    # Save changes in database
    connection.commit()

    # Close cursor and connection
    cursor.close()
    connection.close()

    # Redirect to students page
    return redirect('/students')


# Attendance Page
@app.route('/attendance', methods=['GET', 'POST'])
def attendance():

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # Save attendance details from the attendance form
    if request.method == 'POST':

        # Get form data
        student_id = request.form['student_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remarks = request.form['remark']

        query = """
            INSERT INTO attendance
            (
                student_id,
                attendance_date,
                attendance_status,
                remark
            )
            VALUES
            (%s, %s, %s, %s)
        """

        # Execute query
        cursor.execute(
            query,
            (
                student_id,
                attendance_date,
                attendance_status,
                remarks
            )
        )

        # Save changes
        connection.commit()

        # Close connection
        cursor.close()
        connection.close()

        # Redirect to attendance page
        return redirect('/attendance')

    # Fetch all students
    query = """
        SELECT *
        FROM students
        ORDER BY first_name ASC
    """

    cursor.execute(query)

    # Fetch students
    student_list = cursor.fetchall()

    # Close connection
    cursor.close()
    connection.close()

    # Load page
    return render_template(
        'attendance.html',
        students=student_list
    )


# Attendance Report Page
@app.route('/attendance_report')
def attendance_report():

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # SQL query with INNER JOIN
    query = """
        SELECT
            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remark,
            students.first_name,
            students.last_name,
            students.course_name

        FROM attendance

        INNER JOIN students
            ON attendance.student_id = students.student_id

        ORDER BY attendance.attendance_id DESC
    """

    # Execute query
    cursor.execute(query)

    # Fetch records
    attendance_list = cursor.fetchall()

    # Close connection
    cursor.close()
    connection.close()

    # Page load
    return render_template(
        'attendance_report.html',
        attendance_records=attendance_list
    )

# Add Task Page
@app.route('/add_task', methods=['GET', 'POST'])
def add_task():

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # Save task details from the form
    if request.method == 'POST':

        # Get form data
        task_name = request.form['task_name']
        due_date = request.form['due_date']
        task_description = request.form['task_description']
        maximum_marks = request.form['maximum_marks']

        query = """
            INSERT INTO tasks
            (
                task_name,
                due_date,
                task_description,
                maximum_marks
            )
            VALUES (%s, %s, %s, %s)
        """

        # Execute query
        cursor.execute(
            query,
            (
                task_name,
                due_date,
                task_description,
                maximum_marks
            )
        )

        # Save changes
        connection.commit()

        # Close connection
        cursor.close()
        connection.close()

        # Redirect to all tasks page
        return redirect('/tasks')

    # Close connection
    cursor.close()
    connection.close()

    # Load Add Task page
    return render_template('add_task.html')


# All Tasks Page
@app.route('/tasks')
def tasks():

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # Fetch all tasks
    query = """
        SELECT *
        FROM tasks
        ORDER BY task_id DESC
    """

    # Execute query
    cursor.execute(query)

    # Fetch task records
    task_list = cursor.fetchall()

    # Close connection
    cursor.close()
    connection.close()

    # Load Tasks page
    return render_template(
        'task.html',
        tasks=task_list
    )

#Assign task to student
@app.route('/assign_task', methods=['GET', 'POST'])
def assign_task():

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # Save assigned task details from the form
    if request.method == 'POST':

        # Get form data
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        remarks = request.form['remarks']

        # Insert assigned task details into database
        query = """
            INSERT INTO student_tasks
            (
                student_id,
                task_id,
                marks_obtained,
                submission_date,
                submission_status,
                remarks
            )
            VALUES (%s, %s, %s, CURDATE(), %s, %s)
        """

        # Execute query
        cursor.execute(
            query,
            (
                student_id,
                task_id,
                marks_obtained,
                submission_status,
                remarks
            )
        )

        # Save changes
        connection.commit()

        # Close connection
        cursor.close()
        connection.close()

        # Redirect to Student Tasks Report page
        return redirect('/student_tasks')

    # Fetch all students
    cursor.execute("""
        SELECT *
        FROM students
        ORDER BY first_name ASC
    """)

    # Store student records
    student_list = cursor.fetchall()

    # Fetch all tasks
    cursor.execute("""
        SELECT *
        FROM tasks
        ORDER BY task_name ASC
    """)

    # Store task records
    task_list = cursor.fetchall()

    # Close connection
    cursor.close()
    connection.close()

    # Load Assign Task page
    return render_template(
        'assign_task.html',
        students=student_list,
        tasks=task_list
    )

#students assign tasks
# Student Tasks Report Page
@app.route('/student_tasks')
def student_tasks():

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # Fetch student task details
    query = """
        SELECT
            student_tasks.student_task_id,
            students.first_name,
            students.last_name,
            tasks.task_name,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            tasks.maximum_marks,
            student_tasks.submission_date,
            student_tasks.remarks
        FROM student_tasks

        INNER JOIN students
            ON student_tasks.student_id = students.student_id

        INNER JOIN tasks
            ON student_tasks.task_id = tasks.task_id

        ORDER BY student_tasks.student_task_id DESC
    """

    # Execute query
    cursor.execute(query)

    # Fetch student task records
    task_records = cursor.fetchall()

    # Close connection
    cursor.close()
    connection.close()

    # Load Student Tasks Report page
    return render_template(
        'student_tasks.html',
        task_records=task_records
    )

# Attendance Summary Page
@app.route('/attendance_summary')
def attendance_summary():

    connection = get_database_connection()
    cursor = connection.cursor(dictionary=True)

    # Date wise attendance summary
    query = """
        SELECT
            attendance_date,
            COUNT(attendance_id) AS total_records,

            SUM(
                CASE
                    WHEN LOWER(attendance_status) = 'present'
                    THEN 1 ELSE 0
                END
            ) AS present,

            SUM(
                CASE
                    WHEN LOWER(attendance_status) = 'absent'
                    THEN 1 ELSE 0
                END
            ) AS absent,

            SUM(
                CASE
                    WHEN LOWER(attendance_status) = 'leave'
                    THEN 1 ELSE 0
                END
            ) AS leave_count

        FROM attendance
        GROUP BY attendance_date
        ORDER BY attendance_date DESC
    """

    cursor.execute(query)
    attendance_summary = cursor.fetchall()

    cursor.close()
    connection.close()

    return render_template(
        'attendance_summary.html',
        attendance_summary=attendance_summary
    )

# Performance Report Page
@app.route('/performance_report')
def performance_report():

    # Create database connection
    connection = get_database_connection()

    # Create cursor object
    cursor = connection.cursor(dictionary=True)

    # Fetch student performance details
    query = """
        SELECT
            students.student_id,
            students.first_name,
            students.last_name,
            tasks.task_name,
            student_tasks.marks_obtained,
            tasks.maximum_marks,
            student_tasks.submission_status,
            student_tasks.submission_date,

            ROUND(
                COALESCE(
                    student_tasks.marks_obtained * 100.0
                    / NULLIF(tasks.maximum_marks, 0),
                    0
                ),
                2
            ) AS percentage

        FROM student_tasks

        INNER JOIN students
            ON student_tasks.student_id = students.student_id

        INNER JOIN tasks
            ON student_tasks.task_id = tasks.task_id

        ORDER BY students.student_id ASC
    """

    # Execute query
    cursor.execute(query)

    # Fetch performance records
    performance_records = cursor.fetchall()

    # Close cursor and connection
    cursor.close()
    connection.close()

    # Load Performance Report page
    return render_template(
        'performance_report.html',
        performance_records=performance_records
    )

# Logout Page
@app.route('/logout')
def logout():

    # Clear session data
    session.clear()

    # Redirect to Dashboard
    return redirect('/login')

# Login Page
@app.route('/login', methods=['GET', 'POST'])
def login():

    # If form is submitted
    if request.method == 'POST':

        # Get username and password
        username = request.form['username']
        password = request.form['password']

        # Check login details
        if username == 'admin' and password == 'admin123':

            # Store username in session
            session['username'] = username

            # Redirect to Dashboard
            return redirect('/')

        else:
            # Show error message
            return render_template(
                'login.html',
                error='Invalid Username or Password'
            )

    # Display Login Page
    return render_template('login.html')



if __name__ == '__main__':
    app.run(debug=True)
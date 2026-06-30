from flask import Flask, render_template, request, redirect, session
from flask_mysqldb import MySQL

app = Flask(__name__)
app.secret_key = "secret"

# MySQL Config
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'root'
app.config['MYSQL_DB'] = 'hospital_db'

mysql = MySQL(app)

# ================= AUTO CREATE TABLES =================
def init_db():
    cur = mysql.connection.cursor()

    # USERS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(50),
        password VARCHAR(50)
    )
    """)

    # PATIENTS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS patients (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100),
        age INT,
        gender VARCHAR(10),
        address VARCHAR(255),
        disease VARCHAR(100)
    )
    """)

    # DOCTORS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS doctors (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100),
        specialization VARCHAR(100),
        availability VARCHAR(20),
        timing VARCHAR(50)
    )
    """)

    # APPOINTMENTS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS appointments (
        id INT AUTO_INCREMENT PRIMARY KEY,
        patient_id INT,
        doctor_id INT
    )
    """)

    # AMBULANCE
    cur.execute("""
    CREATE TABLE IF NOT EXISTS ambulance (
        id INT AUTO_INCREMENT PRIMARY KEY,
        name VARCHAR(100),
        location VARCHAR(100),
        phone VARCHAR(20),
        status VARCHAR(20)
    )
    """)

    # INSERT DEFAULT USER (only once)
    cur.execute("SELECT * FROM users WHERE username='admin'")
    if not cur.fetchone():
        cur.execute("INSERT INTO users (username, password) VALUES ('admin', 'admin123')")

    mysql.connection.commit()
    cur.close()


# ================= HOME =================
@app.route('/')
def home():
    return redirect('/login')


# ================= LOGIN =================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        cur = mysql.connection.cursor()
        cur.execute("SELECT * FROM users WHERE username=%s", (username,))
        user = cur.fetchone()
        cur.close()

        if user:
            if password == user[2]:
                session['user'] = username
                return redirect('/dashboard')
            else:
                return "Invalid Password"
        else:
            return "Invalid Username"

    return render_template('login.html')


# ================= DASHBOARD =================
@app.route('/dashboard')
def dashboard():
    if 'user' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()

    cur.execute("SELECT COUNT(*) FROM patients")
    patients = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM doctors")
    doctors = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM appointments")
    appointments = cur.fetchone()[0]

    cur.close()

    return render_template("dashboard.html",
                           patients=patients,
                           doctors=doctors,
                           appointments=appointments)


# ================= PATIENTS =================
@app.route('/patients')
def patients():
    if 'user' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM patients")
    data = cur.fetchall()
    cur.close()

    return render_template('patients.html', patients=data)


@app.route('/add_patient', methods=['POST'])
def add_patient():
    name = request.form.get('name')
    age = request.form.get('age')
    gender = request.form.get('gender')
    address = request.form.get('address')
    disease = request.form.get('disease')

    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO patients (name, age, gender, address, disease)
        VALUES (%s, %s, %s, %s, %s)
    """, (name, age, gender, address, disease))

    mysql.connection.commit()
    cur.close()

    return redirect('/patients')


# ================= DOCTORS =================
@app.route('/doctors')
def doctors():
    if 'user' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM doctors")
    data = cur.fetchall()
    cur.close()

    return render_template('doctors.html', doctors=data)


@app.route('/add_doctor', methods=['POST'])
def add_doctor():
    name = request.form.get('name')
    specialization = request.form.get('specialization')
    availability = request.form.get('availability')
    timing = request.form.get('timing')

    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO doctors (name, specialization, availability, timing)
        VALUES (%s, %s, %s, %s)
    """, (name, specialization, availability, timing))

    mysql.connection.commit()
    cur.close()

    return redirect('/doctors')


# ================= APPOINTMENTS =================
@app.route('/appointments')
def appointments():
    if 'user' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()

    cur.execute("""
        SELECT a.id, p.name, d.name
        FROM appointments a
        JOIN patients p ON a.patient_id = p.id
        JOIN doctors d ON a.doctor_id = d.id
    """)
    data = cur.fetchall()

    cur.execute("SELECT * FROM patients")
    patients = cur.fetchall()

    cur.execute("SELECT * FROM doctors")
    doctors = cur.fetchall()

    cur.close()

    return render_template('appointments.html',
                           appointments=data,
                           patients=patients,
                           doctors=doctors)


@app.route('/add_appointment', methods=['POST'])
def add_appointment():
    patient_id = request.form.get('patient_id')
    doctor_id = request.form.get('doctor_id')

    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO appointments (patient_id, doctor_id)
        VALUES (%s, %s)
    """, (patient_id, doctor_id))

    mysql.connection.commit()
    cur.close()

    return redirect('/appointments')


# ================= AMBULANCE =================
@app.route('/ambulance')
def ambulance():
    if 'user' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM ambulance")
    data = cur.fetchall()
    cur.close()

    return render_template('ambulance.html', ambulance=data)


@app.route('/book_ambulance', methods=['POST'])
def book_ambulance():
    name = request.form.get('name')
    location = request.form.get('location')
    phone = request.form.get('phone')
    status = "Booked"

    cur = mysql.connection.cursor()
    cur.execute("""
        INSERT INTO ambulance (name, location, phone, status)
        VALUES (%s, %s, %s, %s)
    """, (name, location, phone, status))

    mysql.connection.commit()
    cur.close()

    return redirect('/ambulance')


# ================= LOGOUT =================
@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/login')


# ================= RUN =================
if __name__ == "__main__":
    with app.app_context():
        init_db()   # 🔥 auto fix tables

    app.run(debug=True)
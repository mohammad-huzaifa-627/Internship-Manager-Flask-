from flask import Flask, render_template, request, session, url_for, redirect, flash
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv
import os
from werkzeug.utils import secure_filename

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
db= SQLAlchemy(app)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(200), unique=True, nullable=False)
    password = db.Column(db.String(20), nullable=False)
    is_active = db.Column(db.Boolean, default=True)

class Student(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(20), nullable = False)
    age = db.Column(db.Integer)
    gender = db.Column(db.String(7))
    class_name = db.Column(db.String(100))
    description = db.Column(db.Text)
    interests = db.Column(db.String(200))
    career_choice = db.Column(db.String(50))
    profile_pic = db.Column(db.String(200))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable = False)



@app.route("/")
def home():
    return render_template("index.html")




@app.route("/login", methods=['POST'])
def login():
    email = request.form['mail']
    # return f"Got Mail: {email}"
    password = request.form['pass']

    user = User.query.filter_by(email=email).first()

    if user and user.password == password:
        session['user_email'] = email 
        session['user_id'] = user.id
        return redirect(url_for('dashboard'))

    else:
        flash("Invalid email or password, Try Again!")
        return redirect(url_for('home'))

@app.route('/dashboard')
def dashboard():
    if 'user_email' not in session:
        return redirect(url_for('home'))
    recent_students = Student.query.filter_by(user_id = session["user_id"]).order_by(Student.id.desc()).limit(3).all()
    return render_template('dashboard.html', email = session['user_email'], recent_students = recent_students)

@app.route("/students")
def students():
    if 'user_id' not in session:
        return redirect(url_for('home'))
    all_students = Student.query.filter_by(user_id = session['user_id']).all()
    return render_template("students.html", students = all_students)



@app.route("/new_student", methods = ["POST"])
def new_student():
    if 'user_id' not in session:
        return redirect(url_for('home'))
    g_name = request.form['name']
    g_age = request.form['age']
    g_gender = request.form['gender']
    g_class_name = request.form['class_name']
    g_description = request.form['description']
    g_interests = request.form['interests']
    g_career_choice = request.form["career_choice"]

    file = request.files.get('profile_pic')
    filename = None
    if file and file.filename != '':
        filename = secure_filename(file.filename)
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))

    new_student = Student(
        name = g_name,
        age = g_age,
        gender = g_gender,
        class_name = g_class_name,
        description = g_description,
        interests = g_interests,
        career_choice = g_career_choice,
        profile_pic = filename, 
        user_id = session['user_id']
    )

    db.session.add(new_student)
    db.session.commit()

    flash (f"{g_name} has been added to the database!")
    return redirect(url_for('students'))

@app.route('/students/new')
def new_student_form():
    if 'user_id' not in session:
        return redirect(url_for('home'))
    return render_template("add_student.html")

@app.route("/students/<int:student_id>/delete", methods = ["POST"])
def delete_student(student_id):
    if 'user_id' not in session:
        return redirect(url_for('home'))
    
    student = Student.query.get_or_404(student_id)
    
    if student.user_id != session['user_id']:
        return "Not Authorized, 403!"
    db.session.delete(student)
    db.session.commit()
    flash(f'{student.name} has been deleted!')
    return redirect(url_for('students'))

@app.route("/students/<int:student_id>/edit", methods = ['POST','GET'])
def edit_student(student_id):
    if 'user_id' not in session:
        return redirect(url_for('home'))
    student = Student.query.get_or_404(student_id)
    if student.user_id != session['user_id']:
        return "Not Authorized", 403
    if request.method == "POST":
        student.name = request.form["name"]
        student.age = request.form["age"]
        student.gender = request.form["gender"]
        student.class_name = request.form["class_name"]
        student.description = request.form["description"]
        student.interests = request.form["interests"]
        student.career_choice = request.form["career_choice"]
        
        file = request.files.get('profile_pic')
        if file and file.filename != "":
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            student.profile_pic = filename

        db.session.commit()
        flash(f"{student.name}'s profile has been updated.")
        return redirect(url_for('students'))

    return render_template("edit_student.html", student = student)


@app.route("/account")
def account():
    if 'user_id' not in session:
        return redirect(url_for('home'))
    return "Accounts Tab is coming soon!"

@app.route('/logout')
def logout():
    session.pop('user_email', None)
    session.pop('user_id', None)
    return redirect(url_for("home"))



@app.route('/signup')
def signup_page():
    return render_template('signup.html')

@app.route('/sign_up', methods = ['POST'])
def signup():
    typed_email = request.form['new_email']
    typed_password = request.form['new_pass']
    conf_pass = request.form['conf_pass']
    
    if typed_password != conf_pass:
        flash("Passwords do not match!")
        return redirect(url_for('signup_page'))
    
    existing_user = User.query.filter_by(email=typed_email).first()
    if existing_user:
        flash ("An account with this email already exists!")
        return redirect(url_for("signup_page"))

    new_user = User (email = typed_email, password = typed_password)
    db.session.add(new_user)
    db.session.commit()

    return redirect(url_for('home'))




@app.route('/whoami')
def whoami():
    if 'user_email' in session:
        return f"You are logged in as {session['user_email']}"
    else:
        return "You are not logged in"

if __name__ == '__main__':
    app.run(debug=True)
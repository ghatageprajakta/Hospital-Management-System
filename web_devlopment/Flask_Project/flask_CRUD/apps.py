from flask import Flask, render_template, request, redirect, flash, url_for
from flask_sqlalchemy import SQLAlchemy


app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///student.sqlite3'
app.config['SECRET_KEY']='dev'
app.app_context().push()

db=SQLAlchemy(app)
class Students(db.Model):
    id = db.Column('student_id', db.Integer, primary_key=True)
    name = db.Column(db.String(100))
    city = db.Column(db.String(50))
    addr = db.Column(db.String(200))
    pin = db.Column(db.String(10))
    
    def __init__(self, name, city, addr, pin):
        self.name = name
        self.city = city
        self.addr = addr
        self.pin = pin
 

@app.route('/')
def index():
    studs=Students.query.all()
    return render_template("index.html",students=studs)

@app.route("/new", methods = ['GET', 'POST'])
def new():
    if request.method == 'POST':
        if not request.form['name'] or not request.form['city'] or not request.form['addr'] or not request.form['pin']:
            flash("Please enter all the fields", 'error')
        else:
            std = Students(request.form['name'], request.form['city'],
                           request.form['addr'], request.form['pin'])
            db.session.add(std)
            db.session.commit()
            flash("Record added Successfully!")
            return redirect(url_for('index'))
        
    return render_template('new.html')

@app.route("/update/<int:student_id>",methods=['GET','POST'])
def update_student(student_id):
    std=Students.query.get_or_404(student_id)
    if request.method=='POST':
        std.name=request.form['name']
        std.city=request.form['city']
        std.addr=request.form['addr']
        std.pin=request.form['pin']
        db.session.commit()
        return redirect(url_for('index'))
    return render_template("update.html",student=std)

@app.route("/delete/<int:student_id>",methods=['GET','POST'])
def delete_student(student_id):
     std=Students.query.get_or_404(student_id)
     if request.method=='POST':
        db.session.delete(std)
        db.session.commit()
        return redirect(url_for('index'))
     
     return render_template("delete.html",student=std)

if __name__=='__main__':
    
    db.create_all()
    app.run(debug=True)

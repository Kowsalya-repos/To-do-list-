from flask import Flask, render_template, request, redirect, session
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)
app.secret_key = 'secret'
client = MongoClient('mongodb://localhost:27017/')
db = client['todo_app']

@app.route('/')
def index():
    return render_template('login.html')

@app.route('/login', methods=['POST'])
def login():
    username = request.form['username']
    password = request.form['password']
    user = db.users.find_one({'name': username, 'password': password})
    if user:
        session['user'] = user['name']
        return redirect('/dashboard')
    return "Invalid credentials"

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        db.users.insert_one({
            'name': request.form['name'],
            'dob': request.form['dob'],
            'gender': request.form['gender'],
            'password': request.form['password']
        })
        return redirect('/')
    return render_template('signup.html')

@app.route('/forgot', methods=['GET', 'POST'])
def forgot():
    if request.method == 'POST':
        name = request.form['name']
        dob = request.form['dob']
        user = db.users.find_one({'name': name, 'dob': dob})
        if user:
            session['user'] = user['name']
            return redirect('/dashboard')
        else:
            return "Hint: Birth Year is " + dob[:4]
    return render_template('forgot.html')

@app.route('/dashboard', methods=['GET'])
def dashboard():
    if 'user' in session:
        user = session['user']
        tasks = list(db.tasks.find({'user': user}).sort('priority', 1))
        return render_template('dashboard.html', username=user, tasks=tasks)
    return redirect('/')

@app.route('/add_task', methods=['POST'])
def add_task():
    if 'user' in session:
        db.tasks.insert_one({
            'user': session['user'],
            'task': request.form['task'],
            'priority': int(request.form['priority']),
            'completed': False
        })
    return redirect('/dashboard')

@app.route('/update_task', methods=['POST'])
def update_task():
    task_id = request.form['task_id']
    completed = 'completed' in request.form
    db.tasks.update_one({'_id': ObjectId(task_id)}, {'$set': {'completed': completed}})
    return redirect('/dashboard')

@app.route('/view', methods=['GET'])
def view():
    return redirect('/dashboard')

if __name__ == '__main__':
    app.run(debug=True)

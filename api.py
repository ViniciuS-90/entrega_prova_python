# python -m venv venv
# source venv/bin/activate
# pip install Flask flask_sqlalchemy

import json
from flask import Flask, request, Response
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///todo.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelo Tabelas Relacionadas

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))

class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))

class Task(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(200))
    is_completed = db.Column(db.Boolean, default=False)
    # chave estrangeira para User e Category
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=True) 

# Rotas

@app.route('/')
def home():
    try:
        with open('index.html', 'r') as f:
            return f.read()
    except FileNotFoundError:
        return "No index.html found. Please create it."

@app.route('/tasks', methods=['GET'])
def get_all_tasks():
    tasks = Task.query.all()
    output = []
    
    for task in tasks:
        user = User.query.get(task.user_id) if task.user_id else None
        category = Category.query.get(task.category_id) if task.category_id else None
        
        task_data = {
            'id': task.id,
            'description': task.description,
            'is_completed': task.is_completed,
            'user': user.name if user else "Unknown",
            'category': category.name if category else None 
        }
        output.append(task_data)
    
    return Response(json.dumps({'tasks': output}), mimetype='application/json')

@app.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    
    # checagem de categoria
    cat_id = None
    if data.get('category_name'):
        cat_name = data.get('category_name')
        existing_cat = Category.query.filter_by(name=cat_name).first()
        if existing_cat:
            cat_id = existing_cat.id
        else:
            new_cat = Category(name=cat_name)
            db.session.add(new_cat)
            db.session.commit()
            cat_id = new_cat.id

    new_task = Task(
        description=data['description'],
        user_id=1, 
        category_id=cat_id,
        is_completed=False
    )
    
    db.session.add(new_task)
    db.session.commit()
    
    return Response(json.dumps({'message': 'Task created'}), status=201, mimetype='application/json')

@app.route('/tasks/<int:id>', methods=['PUT'])
def update_task(id):
    data = request.get_json()
    task = Task.query.get(id)
    if task:
        if 'is_completed' in data:
            task.is_completed = data['is_completed']
        db.session.commit()
    return Response(json.dumps({'message': 'Updated'}), mimetype='application/json')

@app.route('/tasks/<int:id>', methods=['DELETE'])
def delete_task(id):
    task = Task.query.get(id)
    if task:
        db.session.delete(task)
        db.session.commit()
    return Response(json.dumps({'message': 'Deleted'}), mimetype='application/json')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not User.query.first():
            db.session.add(User(name="user1"))
            db.session.commit()
            
    app.run(debug=True)
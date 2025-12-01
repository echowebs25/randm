from flask import Flask, render_template, redirect, url_for, request
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin, LoginManager, login_required, login_user, logout_user, current_user
from flask_bcrypt import Bcrypt

app = Flask(__name__)
app.secret_key = "my_secret_key"

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "login"

app.config['SECRET_KEY'] = 'a/L4z£d9+,H)8C'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///site.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False    

db = SQLAlchemy(app)    
bcrypt = Bcrypt(app)


class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)

    def __repr__(self):
        return f"User('{self.email}')"

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
@login_required
def index():
    return render_template('index.html', username=current_user.id)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')


        existing_user = User.query.filter_by(email=email).first()
        if existing_user:
            return "User already exists"

        
        hashedPassword = bcrypt.generate_password_hash(password).decode('utf-8')

        user = User(email=email, password=hashedPassword)

        db.session.add(user)
        db.session.commit()

        return redirect(url_for('login'))
    return render_template('register_page.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        user = User.query.filter_by(email=email).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('index'))
        else:
            return "Login Unsuccessful. Please check email and password"
    return render_template('login_page.html') 

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
        

@app.route('/appointments')
def appointments():
    return render_template('appointments.html')
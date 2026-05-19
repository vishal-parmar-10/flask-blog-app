from flask import Flask, request, render_template, redirect, flash, url_for
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from datetime import datetime

app = Flask(__name__)

app.secret_key = 'super'

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///blog.db'

db = SQLAlchemy(app)

login_manager = LoginManager(app)

login_manager.login_view = 'login'


class User(UserMixin, db.Model):

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(100), nullable=False, unique=True)

    password = db.Column(db.String(100), nullable=False)


class Blog(db.Model):

    id = db.Column(db.Integer, primary_key=True)

    title = db.Column(db.String(200), nullable=False)

    content = db.Column(db.Text, nullable=False)

    date_created = db.Column(db.DateTime, default=datetime.now)

    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)


@login_manager.user_loader
def load_user(user_id):

    return User.query.get(int(user_id))


@app.route('/signup', methods=['GET', 'POST'])
def signup():

    if request.method == 'POST':

        exists_user = User.query.filter_by(
            email=request.form['email']
        ).first()

        if exists_user:

            flash("Email already exists")

            return redirect(url_for('login'))

        user1 = User(
            name=request.form['name'],
            email=request.form['email'],
            password=request.form['password']
        )

        db.session.add(user1)

        db.session.commit()

        flash("Signup successful")

        return redirect(url_for('login'))

    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        user1 = User.query.filter_by(
            email=request.form['email'],
            password=request.form['password']
        ).first()

        if user1:

            login_user(user1)

            flash("Login successful")

            return redirect(url_for('home'))

        flash("Invalid email or password")

    return render_template('login.html')


@app.route('/')
@login_required
def home():

    blogs = Blog.query.order_by(
        Blog.date_created.desc()
    ).all()

    return render_template(
        'index.html',
        blogs=blogs
    )


@app.route('/create-blog', methods=['GET', 'POST'])
@login_required
def create_blog():

    if request.method == 'POST':

        blog1 = Blog(
            title=request.form['title'],
            content=request.form['content'],
            user_id=current_user.id
        )

        db.session.add(blog1)

        db.session.commit()

        flash("Blog created successfully")

        return redirect(url_for('home'))

    return render_template('create_blog.html')


@app.route('/blog/<int:id>')
@login_required
def blog_detail(id):

    blog = Blog.query.get_or_404(id)

    author = User.query.get(blog.user_id)

    return render_template(
        'blog_detail.html',
        blog=blog,
        author=author
    )


@app.route('/update-blog/<int:id>', methods=['GET', 'POST'])
@login_required
def update_blog(id):

    blog = Blog.query.get_or_404(id)

    if blog.user_id != current_user.id:

        flash("Access denied")

        return redirect(url_for('home'))

    if request.method == 'POST':

        blog.title = request.form['title']

        blog.content = request.form['content']

        db.session.commit()

        flash("Blog updated successfully")

        return redirect(url_for('home'))

    return render_template(
        'update_blog.html',
        blog=blog
    )


@app.route('/delete-blog/<int:id>')
@login_required
def delete_blog(id):

    blog = Blog.query.get_or_404(id)

    if blog.user_id != current_user.id:

        flash("Access denied")

        return redirect(url_for('home'))

    db.session.delete(blog)

    db.session.commit()

    flash("Blog deleted successfully")

    return redirect(url_for('home'))


@app.route('/logout')
@login_required
def logout():

    logout_user()

    flash("Logged out successfully")

    return redirect(url_for('login'))


if __name__ == '__main__':

    with app.app_context():

        db.create_all()

    app.run(debug=True)
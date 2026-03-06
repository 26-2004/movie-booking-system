from flask import Flask, render_template, request, redirect, url_for, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import uuid

app = Flask(__name__)
app.secret_key = "moviemagic_secret"

# ---------------- LOCAL DATABASE ----------------

users_db = {}
bookings_db = {}

movies_db = {
    "1": {
        "movie_id": "1",
        "title": "RRR",
        "genre": "Action",
        "language": "Telugu",
        "duration": "3h",
        "price": "250",
        "rating": "9",
        "theater": "PVR Cinemas",
        "address": "Bangalore",
        "description": "Epic action drama movie",
        "image": "https://upload.wikimedia.org/wikipedia/en/d/d7/RRR_Poster.jpg",
        "trailer": "https://www.youtube.com/watch?v=f_vbAtFSEc0"
    },
    "2": {
        "movie_id": "2",
        "title": "KGF Chapter 2",
        "genre": "Action",
        "language": "Kannada",
        "duration": "2h 45m",
        "price": "220",
        "rating": "8.5",
        "theater": "INOX",
        "address": "Hyderabad",
        "description": "Rocky continues his empire story",
        "image": "https://upload.wikimedia.org/wikipedia/en/5/5e/K.G.F_Chapter_2.jpg",
        "trailer": "https://www.youtube.com/watch?v=JKa05nyUmuQ"
    },
    "3": {
        "movie_id": "3",
        "title": "Interstellar",
        "genre": "Sci-Fi",
        "language": "English",
        "duration": "2h 49m",
        "price": "200",
        "rating": "9",
        "theater": "Cinepolis",
        "address": "Mumbai",
        "description": "Journey through space and time",
        "image": "https://upload.wikimedia.org/wikipedia/en/b/bc/Interstellar_film_poster.jpg",
        "trailer": "https://www.youtube.com/watch?v=zSWdZVtXT7E"
    }
}

# ---------------- HOME ----------------

@app.route('/')
def index():
    return render_template('index.html')

# ---------------- SIGNUP ----------------

@app.route('/signup', methods=['GET','POST'])
def signup():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = generate_password_hash(request.form['password'])

        if email in users_db:
            flash("Email already registered","danger")
            return redirect(url_for('signup'))

        users_db[email] = {
            "name": name,
            "email": email,
            "password": password
        }

        flash("Account created successfully! Please login.","success")
        return redirect(url_for('login'))

    return render_template('signup.html')

# ---------------- LOGIN ----------------

@app.route('/login', methods=['GET','POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        if email == "admin@moviemagic.com" and password == "admin123":
            session['user'] = {
                "name":"Admin",
                "email":email,
                "is_admin":True
            }
            return redirect(url_for('admin_dashboard'))

        user = users_db.get(email)

        if user and check_password_hash(user['password'],password):
            session['user'] = user
            return redirect(url_for('dashboard'))

        flash("Invalid credentials","danger")

    return render_template('login.html')

# ---------------- LOGOUT ----------------

@app.route('/logout')
def logout():
    session.pop('user',None)
    return redirect(url_for('index'))

# ---------------- DASHBOARD ----------------

@app.route('/dashboard')
def dashboard():

    if 'user' not in session:
        return redirect(url_for('login'))

    movies = list(movies_db.values())

    return render_template('dashboard.html',movies=movies)
@app.route('/movie/<movie_id>')
def movie_details(movie_id):

    if 'user' not in session:
        return redirect(url_for('login'))

    movie = movies_db.get(movie_id)

    if not movie:
        flash("Movie not found", "danger")
        return redirect(url_for('dashboard'))

    return render_template("movie_details.html", movie=movie)

# ---------------- ADMIN DASHBOARD ----------------

@app.route('/admin')
def admin_dashboard():

    if 'user' not in session or not session['user'].get("is_admin"):
        return redirect(url_for('login'))

    movies = list(movies_db.values())

    return render_template('admin.html',movies=movies)

# ---------------- ADD MOVIE ----------------

@app.route('/add_movie', methods=['POST'])
def add_movie():

    if 'user' not in session or not session['user'].get("is_admin"):
        return redirect(url_for('login'))

    movie_id = str(uuid.uuid4())

    movie = {
        "movie_id":movie_id,
        "title":request.form['title'],
        "genre":request.form['genre'],
        "language":request.form['language'],
        "duration":request.form['duration'],
        "price":request.form['price'],
        "rating":request.form['rating'],
        "theater":request.form['theater'],
        "address":request.form['address'],
        "description":request.form['description'],
        "image":request.form['image'],
        "trailer":request.form['trailer']
    }

    movies_db[movie_id] = movie

    flash("Movie added successfully!","success")
    return redirect(url_for('admin_dashboard'))

# ---------------- DELETE MOVIE ----------------

@app.route('/delete_movie/<movie_id>')
def delete_movie(movie_id):

    if 'user' not in session or not session['user'].get("is_admin"):
        return redirect(url_for('login'))

    movies_db.pop(movie_id,None)

    flash("Movie deleted","success")
    return redirect(url_for('admin_dashboard'))

# ---------------- BOOKING ----------------

@app.route('/booking')
def booking():

    if 'user' not in session:
        return redirect(url_for('login'))

    return render_template(
        'booking.html',
        movie=request.args.get('movie'),
        theater=request.args.get('theater'),
        address=request.args.get('address'),
        price=request.args.get('price')
    )

# ---------------- PAYMENT ----------------

@app.route('/payment', methods=['POST'])
def payment():

    if 'user' not in session:
        return redirect(url_for('login'))

    return render_template('payment.html',booking_details=request.form)

# ---------------- CONFIRM BOOKING ----------------

@app.route('/confirm_booking', methods=['POST'])
def confirm_booking():

    if 'user' not in session:
        return redirect(url_for('login'))

    data = request.form

    booking_id = "MM-" + str(uuid.uuid4())[:8]

    booking = {
        "booking_id":booking_id,
        "movie_name":data.get("movie"),
        "theater":data.get("theater"),
        "date":data.get("date"),
        "time":data.get("time"),
        "seats":data.get("seats"),
        "amount_paid":data.get("amount"),
        "user":session['user']['email'],
        "booking_time":datetime.now().isoformat()
    }

    bookings_db[booking_id] = booking

    return render_template('confirmation.html',booking=booking)

# ---------------- PROFILE ----------------

@app.route('/profile')
def profile():

    if 'user' not in session:
        return redirect(url_for('login'))

    user_email = session['user']['email']

    user_bookings = []

    for booking in bookings_db.values():
        if booking['user'] == user_email:
            user_bookings.append(booking)

    return render_template(
        'profile.html',
        user=session['user'],
        bookings=user_bookings
    )

# ---------------- RUN SERVER ----------------

if __name__ == "__main__":
    app.run(debug=True)
from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from app import limiter
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
import secrets

from app import db, login_manager, oauth 
from app.models import User, FoodDonation
from app.forms import SignUpForm, LoginForm, GiveFoodForm

bp = Blueprint("main", __name__) #main is the blueprint name ,flask uses it to locate static files and templates 

# ---------------- User Loader ----------------
@login_manager.user_loader #this decorator is used to restore the user data stored in database
def load_user(user_id):
    return User.query.get(int(user_id)) #converts the user string to integer 


# ---------------- Delete expired food ----------------
def delete_expired_food():
    expiry = datetime.utcnow() - timedelta(days=1)
    FoodDonation.query.filter(FoodDonation.timestamp < expiry).delete()
    db.session.commit() 


# ---------------- Landing Page ----------------
@bp.route("/")
def landing():
    return render_template("landing.html")


# ---------------- Signup ----------------
@bp.route("/signup", methods=["GET", "POST"])
def signup():
    form = SignUpForm() #reads input if submitted handles csrf token runs validators
    #if no form is written inside the html code it submits the form to the same url that renders it.
    if form.validate_on_submit():
        email = form.email.data.strip().lower()

        if User.query.filter_by(email=email).first():
            flash("Email already exists", "warning")
            return redirect(url_for("main.login"))

        user = User(
            name=form.name.data.strip(),
            email=email,
            password=generate_password_hash(form.password.data)
        )
        db.session.add(user)
        db.session.commit() 

        login_user(user) #used to store  user_id in session for authentication  
        #sets current_user =actual user and also authenticate it for being used in protect routes 
        flash("Account created successfully!", "success")
        return redirect(url_for("main.give_food"))
    else:
        if form.is_submitted():   # form was POSTed
            print("FORM ERRORS:", form.errors)

    return render_template("signup.html", form=form)


# ---------------- Google Login ----------------
@bp.route("/login/google")
@limiter.limit("2 per minute",
    key_func=lambda: request.remote_addr,
    methods=["POST"]
    )
 #it's job is to redirect the user to google
def login_google():
    redirect_uri = url_for("main.google_callback", _external=True)

    # Generate a cryptographically secure nonce
    nonce = secrets.token_urlsafe(16) #one time  value which protects from replay attacks 
#nonce is like a token number given to a person when he logs in and when he returns the same number is verified 
    # Store nonce in session to verify when google redirects back
    session["google_nonce"] = nonce

    # Send nonce to Google
    return oauth.google.authorize_redirect(
        redirect_uri,
        nonce=nonce
    )
#nonce is always sent to google and then google uses id token (jwt) and then google redirect backs to app and checks whether this is the same nonce 
#id token proves user identification 
#user clicks on login with google then your app sent a nonce to google asking for user verification and then google creates an id token including nonce ,google sends the id token to our app
@bp.route("/login/google/callback")
def google_callback():
    token = oauth.google.authorize_access_token()

    # Retrieve and remove nonce from session
    nonce = session.pop("google_nonce", None) #nonce sent by your app

    # Verify ID token using the same nonce
    user_info = oauth.google.parse_id_token(token, nonce=nonce)
    #this line plays a crucial role
    """ Google’s signature (token is real)
Token is not expired
Token was issued for your app
Nonce inside ID token == nonce from session
    """

    email = user_info["email"]
    name = user_info.get("name", "Google User")

    user = User.query.filter_by(email=email).first()

    if not user:
        user = User(
            name=name,
            email=email,
            password=None  # Google users do not use passwords
        )
        db.session.add(user)
        db.session.commit()

    login_user(user) 
    return redirect(url_for("main.give_food"))


# ---------------- Login ----------------
@bp.route("/login", methods=["GET", "POST"])
@limiter.limit("1 per minute",key_func=lambda: request.remote_addr,
    methods=["POST"]
)
def login():
    if current_user.is_authenticated:  #if user is already log in then he is directed towards the give food page
        return redirect(url_for("main.give_food"))
    form = LoginForm()
    if form.validate_on_submit():
        email = form.email.data.strip().lower()
        user = User.query.filter_by(email=email).first()

        if user and user.password and check_password_hash(user.password, form.password.data): #here user.password is password stored in user table during signup and form.password.data is password given by user now.
            login_user(user, remember=form.remember.data)
            flash("Logged in successfully!", "success")
            return redirect(url_for("main.give_food"))

        flash("Invalid email or password", "danger")

    return render_template("login.html", form=form)


# ---------------- Logout ----------------
@bp.route("/logout")
@login_required # checks whether the current user is authenticated or not 
def logout():
    logout_user() #it pops the user from session and  set the current_user.is_authenticated =false ,anonymous blocks protect routes
    return redirect(url_for("main.landing"))


# ---------------- Give Food ----------------
@bp.route("/give_food", methods=["GET", "POST"])
@login_required
def give_food():
    delete_expired_food()
    form = GiveFoodForm() #the html page lands here as it searches for form

    if form.validate_on_submit():
        donation = FoodDonation(
            description=form.description.data.strip(),
            quantity=form.quantity.data.strip(),
            location=form.location.data.strip().lower(),
            contact_number=form.contact_number.data.strip(),
            user_id=current_user.id
        )
        db.session.add(donation)
        db.session.commit()

        flash("Food listed successfully!", "success")
        return redirect(url_for("main.food_list"))

    return render_template("give_food.html", form=form)#this is important factor connecting both html page and flaskform


# ---------------- Food List ----------------
@bp.route("/food_list")
@login_required
def food_list():
    delete_expired_food()
    foods = FoodDonation.query.order_by(FoodDonation.timestamp.desc()).all()
    return render_template("food_list.html", foods=foods)


# ---------------- About ----------------
@bp.route("/about")
def about():
    return render_template("about.html")


# ---------------- Search ----------------
@bp.route("/search", methods=["POST"])
def search():
    delete_expired_food()
    query = request.form.get("location", "").strip().lower()

    foods = FoodDonation.query.filter(
        FoodDonation.location.ilike(f"%{query}%")
    ).order_by(FoodDonation.timestamp.desc()).all() if query else []

    return render_template("food_list.html", foods=foods, query=query)

@bp.errorhandler(429)
def rate_limit_exceeded(e):
    flash("too many request attempted,please wait and try again","danger")
    redirect(url_for("main.login"))

#if no login_requried is not used then you need to write the code for decorator
"""
def login_required(f):
   @wraps(f)
   def wrapper(*args,**kwargs):
   if not user_logged():
   redirect(url_for("/login"))
   return  f(*args,**kwargs)
return wrapper
"""
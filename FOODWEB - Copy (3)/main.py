import os
from dotenv import load_dotenv
from flask import Flask, render_template, flash, redirect, url_for
from app import db, login_manager, oauth, csrf, limiter

load_dotenv()  # Load environment variables from .env when available

def create_app():
    app = Flask(__name__)  # api foundation this creates your flask api server, url router, web server etc

    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY")
    if not app.config["SECRET_KEY"]:
        raise RuntimeError("SECRET_KEY environment variable is required.")

    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["REMEMBER_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    csrf.init_app(app)  # attach the csrf token to this app; automatically generate the csrf tokens

    BASE_DIR = os.path.abspath(os.path.dirname(__file__))  # this automatically set the path for file
    os.makedirs(os.path.join(BASE_DIR, "instance"), exist_ok=True)  # create the instance folder

    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "DATABASE_URL",
        f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'data.db')}"
    )
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False  # this turns off object modification tracking
    app.config["RATELIMIT_STORAGE_URI"] = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")

    # Google OAuth
    app.config["GOOGLE_CLIENT_ID"] = os.environ.get("GOOGLE_CLIENT_ID")
    app.config["GOOGLE_CLIENT_SECRET"] = os.environ.get("GOOGLE_CLIENT_SECRET")
    if not app.config["GOOGLE_CLIENT_ID"] or not app.config["GOOGLE_CLIENT_SECRET"]:
        raise RuntimeError("GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET environment variables are required.")

    # INIT EXTENSIONS here init_app is an method not file name it states that attach the given extention to the app.
    db.init_app(app)   #it indicates sqlalchemy to use this flask app this is real connection to database
    #now models,queries ,session work
    login_manager.init_app(app) #it manages this logging 
    oauth.init_app(app) #it auth attaches to quiz 
    limiter.init_app(app) 

    def rate_limit_exceeded(e):
        flash("too many request cannot be allowed","danger")
        return redirect(url_for("main.login"))
    app.register_error_handler(429, rate_limit_exceeded)



    oauth.register(
        name="google", #this register google as oauth or openid connect  provider- after this my app comes to know that it needs to talk with the google for login,authentication
        client_id=app.config["GOOGLE_CLIENT_ID"], #this is the public identity of my app on google this is issued by gogle when oauth credential  is created 
        client_secret=app.config["GOOGLE_CLIENT_SECRET"],#app's private password with google used while using token to know that token is sent by your app only 
        server_metadata_url="https://accounts.google.com/.well-known/openid-configuration",
        client_kwargs={"scope": "openid email profile"},
    )

    # ---------------- BLUEPRINT ----------------
    from app.routes import bp
    app.register_blueprint(bp) #attaches routes to flask app.



    # ---------------- CREATE DB ----------------
    with app.app_context(): #activate flask app context
        db.create_all() #scans all models and create table if not exist

    return app


if __name__ == "__main__": #ensures that the file is run only when executed
    app = create_app()
    
    app.run(debug=True)

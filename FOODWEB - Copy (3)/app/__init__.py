from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager,current_user
from authlib.integrations.flask_client import OAuth #used for third party  authentications login like google
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
db = SQLAlchemy() #this later has connecton to db.ini.py(app)
# application factory pattern

login_manager = LoginManager() #it handles the user login session ,handles login behaviour,protecting routes,crededtial verification,password hashing 
login_manager.login_view = "main.login" #if a user tries to login withut signup then it redirects to login page
 #main is blueprint name and login is function inside the blueprint
oauth = OAuth() #it handles third parties authentication client managar
  

  #this file is mainly used to create reusable objects
 
 #empty routes are created here and can also be written as extensiton these are used later.   

 #cache=Cache() Saves DB load and makes app faster.
csrf=CSRFProtect()
 #mail=Mail() reset a password,email verification,login alerts  
def user_or_ip():
    if current_user.is_authenticated:
        return str(current_user.id)
    return get_remote_address()

limiter = Limiter(
    key_func=user_or_ip,
    default_limits=["200 per day", "50 per hour"]
)
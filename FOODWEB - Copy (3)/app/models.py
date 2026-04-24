from datetime import datetime ,date,timedelta
from sqlalchemy import func,distinct #to store the food donation timings
from app import db
from flask_login import UserMixin #usermizin is used for login related methods -is_activated,isanonymous,to fetch data from user table 
#this model doesn't know about main.py but db knows about it

class User(db.Model, UserMixin): #it declares a database  table name user with follwoing columns
    id = db.Column(db.Integer, primary_key=True)   
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False) #no two user of same email can log in
    password = db.Column(db.String(200),unique=True, nullable=True) #the same password is never stored in table,hashed password
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    donations = db.relationship('FoodDonation', backref='user', lazy=True) #one to many relationship-one user can give multiple food donations
 #whenever someone asks for user.donations then automatically take them to fooddonations
class FoodDonation(db.Model): 
    id = db.Column(db.Integer, primary_key=True)
    description = db.Column(db.String(500), nullable=False)
    quantity = db.Column(db.String(100), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    contact_number = db.Column(db.String(50), nullable=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False) #default=datetime.utcnow: Automatically sets current time
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False) 


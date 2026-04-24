from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, TextAreaField, EmailField
from wtforms.validators import DataRequired, Length, Email, EqualTo,ValidationError
from app.models import User
from flask import flash 
class SignUpForm(FlaskForm):
    name = StringField("Full Name", validators=[DataRequired()],render_kw={"placeholder":"enter your name"})
    email = EmailField("Email", validators=[DataRequired(), Email()],render_kw={"placeholder":"enter your email"})
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField("Sign Up")
    def validate_email(self, email):#without this self the python crashes ,python always passes the object as argument, **self is form and email means email field
     if User.query.filter_by(email=email.data).first(): #here email.data is the email given by user 
         raise ValidationError("Email already registered") #it is used to raise an error it stops the code here 

class LoginForm(FlaskForm):
    email = EmailField("Email", validators=[DataRequired(), Email()],render_kw={"placeholder":"enter your email "})
    password = PasswordField("Password", validators=[DataRequired()],render_kw={"placeholder":"enter you passoword"})
    remember = BooleanField("Remember Me")
    submit = SubmitField("Login")

class GiveFoodForm(FlaskForm):
    description = TextAreaField("Food Description", validators=[DataRequired(), Length(min=5)],render_kw={"placeholder":"enter the food item left over "})
    quantity = StringField("Quantity / Servings", validators=[DataRequired()],render_kw={"placeholder":"enter the quantity of food leftover"})
    location = StringField("Pickup Location (Area / City)", validators=[DataRequired()],render_kw={"placeholder":"enter the location where food is left"})
    contact_number = StringField("Contact Number", validators=[DataRequired(), Length(min=10, max=15)])
    submit = SubmitField("Submit Listing")

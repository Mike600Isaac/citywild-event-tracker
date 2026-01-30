from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, FileField, DecimalField,StringField, SelectField, DateField
from wtforms.validators import DataRequired, Email, EqualTo, Length, Optional


from flask_wtf.file import FileAllowed

class RegistrationForm(FlaskForm):
    fname = StringField('First Name', validators=[DataRequired(), Length(min=3, max=100)])
    lname = StringField('Last Name', validators=[DataRequired(), Length(min=3, max=100)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password',validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password',validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField('Register')

class DeleteEventForm(FlaskForm):
    submit = SubmitField('Delete Event')

class OrgRegistrationForm(FlaskForm):
    organization_name = StringField("Organization Name", validators=[DataRequired(), Length(min=2, max=100)])
    contact_phone = StringField("Phone Number", validators=[DataRequired(), Length(min=10, max=15)])
    contact_email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField("Confirm Password", validators=[DataRequired(), EqualTo('password', message='Passwords must match')])
    submit = SubmitField("Register")

class OrgLoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Password", validators=[DataRequired(), Length(min=6)])
    submit = SubmitField("Login")

class LoginForm(FlaskForm):
    email = StringField('Email',validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()] )
    submit = SubmitField('Login')

class ProfileForm(FlaskForm):
    user_lname = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    user_lname = StringField('Full Name', validators=[DataRequired(), Length(min=2, max=100)])
    user_bio = TextAreaField('Bio', validators=[DataRequired()])
    user_img = FileField('Image', validators=[Optional(), FileAllowed(['jpg', 'jpeg', 'png'], 'Images only') ])
    submit = SubmitField('Update Profile')

class AdminLoginForm(FlaskForm):
    email = StringField('Email',validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()] )
    submit = SubmitField('Login')

class OrganizerLoginForm(FlaskForm):
    email = StringField('Email',validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired()] )
    submit = SubmitField('Login')

class ContactUsForm(FlaskForm):
    name = StringField('Your Name', validators=[DataRequired(), Length(min=2, max=100)])
    email = StringField('Your Email', validators=[DataRequired(), Email()])
    subject = StringField('Subject', validators=[DataRequired()])
    message = TextAreaField('Message', validators=[DataRequired(), Length(min=10)])
    submit = SubmitField('Send Message')



class CreateEventForm(FlaskForm):
    title = StringField('Event Title', validators=[DataRequired()])
    lgas = SelectField('Local Govt Area', coerce=int, validators=[DataRequired()])
    time = StringField('Event Time', validators=[DataRequired()])
    start_date = DateField('Start Date', validators=[DataRequired()])
    end_date = DateField('End Date', validators=[DataRequired()])
    venue = StringField('Venue', validators=[DataRequired()])
    location = SelectField('State', coerce=int, validators=[DataRequired()])
    category = SelectField('Category', coerce=int, validators=[DataRequired()])
    price = DecimalField('Price', validators=[Optional()])
    description = TextAreaField('Description', validators=[DataRequired()])
    image = FileField('Event Image', validators=[FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')])
    submit = SubmitField('Create Event')  


class AdminProfileForm(FlaskForm):
    fname = StringField('First Name', validators=[DataRequired(), Length(min=2, max=150)])
    lname = StringField('Last Name', validators=[DataRequired(), Length(min=2, max=150)])
    email = StringField('Email', validators=[DataRequired(), Email(), Length(max=120)])
    phone = StringField('Phone Number', validators=[Length(max=20)])
    address = StringField('Address', validators=[Length(max=255), DataRequired()])
    about = TextAreaField('About / Bio', validators=[Length(max=500)])
    profile_picture = FileField('Profile Picture',validators=[DataRequired(),FileAllowed(['jpg', 'jpeg', 'png'], 'Images only!')])
    submit = SubmitField('Update Profile')


class ChangePasswordForm(FlaskForm):
    current_password = PasswordField('Current Password', validators=[DataRequired()])
    new_password = PasswordField('New Password', validators=[DataRequired()])
    confirm_password = PasswordField('Confirm New Password',validators=[DataRequired(), EqualTo('new_password', message='Passwords must match')])
    submit = SubmitField('Change Password')


class OrgEditProfileForm(FlaskForm):
    organization_name = StringField("Organization Name", validators=[DataRequired(), Length(min=2, max=100)])
    contact_phone = StringField("Phone Number", validators=[DataRequired(), Length(min=10, max=15)])
    contact_email = StringField("Email", validators=[DataRequired(), Email()])
    bio = TextAreaField("Organization Description", validators=[DataRequired(), Length(max=500)])
    website = StringField("Website", validators=[Optional(), Length(max=255)])
    organization_logo = FileField('Organization Logo', validators=[Optional(), FileAllowed(['jpg', 'jpeg', 'png'], 'Images only') ])
    submit = SubmitField("Update Profile")



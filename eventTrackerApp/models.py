from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = 'users'

    user_id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(80), nullable=False)
    last_name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    profile_pic = db.Column(db.String(255))
    gender = db.Column(db.String(10), nullable=True)
    state_id = db.Column(db.Integer, db.ForeignKey('states.state_id'))
    lga_id = db.Column(db.Integer, db.ForeignKey('lgas.lga_id'))
    address = db.Column(db.String(255))
    date_joined = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum('active', 'inactive', 'suspended'), default='active')

    state = db.relationship('State', back_populates='users')
    lga = db.relationship('LGA', back_populates='users')
    admin = db.relationship('Admin', back_populates='user', uselist=False)
    organizer = db.relationship('Organizer', back_populates='user', uselist=False)
    tickets = db.relationship('Ticket', back_populates='user')
    payments = db.relationship('Payment', back_populates='user')
    attendees = db.relationship('Attendee', back_populates='user')
    settings = db.relationship('Setting', back_populates='user')


class Admin(db.Model):
    admin_id = db.Column(db.Integer, primary_key=True)
    fname = db.Column(db.String(150), nullable=False)
    lname = db.Column(db.String(150), nullable=False)
    admin_email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    phone = db.Column(db.String(20))
    address = db.Column(db.String(255))
    profile_picture = db.Column(db.String(255), nullable=True)
    about = db.Column(db.Text)
    created_at = db.Column(db.DateTime)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = db.Column(db.DateTime)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    user = db.relationship('User', back_populates='admin')



class Organizer(db.Model):
    __tablename__ = 'organizers'

    organizer_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    organization_name = db.Column(db.String(150), nullable=False)
    contact_email = db.Column(db.String(120))
    password = db.Column(db.String(255), nullable=False)
    contact_phone = db.Column(db.String(20))
    website = db.Column(db.String(255))
    bio = db.Column(db.Text)
    verified = db.Column(db.Boolean, default=False)
    total_events = db.Column(db.Integer, default=0)
    join_date = db.Column(db.DateTime, default=datetime.utcnow)
    organization_logo = db.Column(db.String(255))

    user = db.relationship('User', back_populates='organizer')
    events = db.relationship('Event', back_populates='organizer',cascade='all, delete-orphan', passive_deletes=True)

class Category(db.Model):
    __tablename__ = 'categories'

    category_id = db.Column(db.Integer, primary_key=True)
    category_name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    events = db.relationship('Event', back_populates='category')


class State(db.Model):
    __tablename__ = 'states'

    state_id = db.Column(db.Integer, primary_key=True)
    state_name = db.Column(db.String(100), nullable=False)

    lgas = db.relationship('LGA', back_populates='state', lazy='joined')
    users = db.relationship('User', back_populates='state')
    events = db.relationship('Event', back_populates='state')

class LGA(db.Model):
    __tablename__ = 'lgas'

    lga_id = db.Column(db.Integer, primary_key=True)
    state_id = db.Column(db.Integer, db.ForeignKey('states.state_id'))
    lga_name = db.Column(db.String(100), nullable=False)

    state = db.relationship('State', back_populates='lgas')
    users = db.relationship('User', back_populates='lga')
    events = db.relationship('Event', back_populates='lga')

class Event(db.Model):
    __tablename__ = 'events'

    event_id = db.Column(db.Integer, primary_key=True)
    organizer_id = db.Column(db.Integer, db.ForeignKey('organizers.organizer_id',ondelete='CASCADE'),nullable=False)
    category_id = db.Column(db.Integer, db.ForeignKey('categories.category_id'))
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time, nullable=False)
    state_id = db.Column(db.Integer, db.ForeignKey('states.state_id'))
    lga_id = db.Column(db.Integer, db.ForeignKey('lgas.lga_id'))
    venue = db.Column(db.String(255))
    price = db.Column(db.Numeric(10, 2))
    total_tickets = db.Column(db.Integer)
    image_url = db.Column(db.String(255))
    status = db.Column(db.Enum('active', 'cancelled', 'completed'), default='active')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    organizer = db.relationship('Organizer', back_populates='events')
    category = db.relationship('Category', back_populates='events')
    state = db.relationship('State', back_populates='events')
    lga = db.relationship('LGA', back_populates='events')
    tickets = db.relationship('Ticket', back_populates='event')
    payments = db.relationship('Payment', back_populates='event')
    attendees = db.relationship('Attendee', back_populates='event')

class Ticket(db.Model):
    __tablename__ = 'tickets'

    ticket_id = db.Column(db.Integer, primary_key=True)
    event_id = db.Column(db.Integer, db.ForeignKey('events.event_id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    ticket_code = db.Column(db.String(80), unique=True, nullable=False)
    purchase_date = db.Column(db.DateTime, default=datetime.utcnow)
    status = db.Column(db.Enum('active', 'used', 'cancelled'), default='active')

    user = db.relationship('User', back_populates='tickets')
    event = db.relationship('Event', back_populates='tickets')
    payments = db.relationship('Payment', back_populates='ticket')


class Payment(db.Model):
    __tablename__ = 'payments'

    payment_id = db.Column(db.Integer, primary_key=True)
    ticket_id = db.Column(db.Integer, db.ForeignKey('tickets.ticket_id'))
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    event_id = db.Column(db.Integer, db.ForeignKey('events.event_id'))
    amount = db.Column(db.Numeric(10, 2))
    method = db.Column(db.Enum('card', 'transfer', 'wallet', 'bank'))
    reference = db.Column(db.String(100))
    status = db.Column(db.Enum('successful', 'failed', 'pending', 'refunded'), default='pending')
    payment_date = db.Column(db.DateTime, default=datetime.utcnow)

    ticket = db.relationship('Ticket', back_populates='payments')
    user = db.relationship('User', back_populates='payments')
    event = db.relationship('Event', back_populates='payments')


class Attendee(db.Model):
    __tablename__ = 'attendees'

    attendee_id = db.Column(db.Integer, primary_key=True)

    event_id = db.Column(
        db.Integer,
        db.ForeignKey('events.event_id'),
        nullable=False
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey('users.user_id'),
        nullable=False
    )

    full_name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(150), nullable=False)
    phone = db.Column(db.String(50))

    tickets_qty = db.Column(db.Integer, default=1)

    payment_status = db.Column(
        db.Enum('pending', 'paid', 'free'),
        default='pending'
    )

    registered_at = db.Column(db.DateTime, default=datetime.utcnow)
    booking_ref = db.Column(db.String(30), unique=True, nullable=True)

    event = db.relationship('Event', back_populates='attendees')
    user = db.relationship('User', back_populates='attendees') 


class Setting(db.Model):
    __tablename__ = 'settings'

    setting_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    setting_key = db.Column(db.String(100), nullable=False)
    setting_value = db.Column(db.String(255))
    updated_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship('User', back_populates='settings')



class ContactUs(db.Model):
    __tablename__ = 'messages'

    message_id = db.Column(db.Integer, primary_key=True)
    # user_id = db.Column(db.Integer, db.ForeignKey('users.user_id'))
    name = db.Column(db.String(100), nullable=False)
    subject = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), nullable=False)
    message = db.Column(db.Text, nullable=False)
    sent_at = db.Column(db.DateTime, default=datetime.utcnow)
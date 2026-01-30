import os
from flask import render_template,redirect,request,session,flash,url_for, jsonify
from sqlalchemy import or_, and_
import uuid, requests, json
from datetime import date
from werkzeug.utils import secure_filename
from werkzeug.security import generate_password_hash,check_password_hash

from flask_dance.contrib.google import make_google_blueprint, google
from flask_dance.contrib.github import make_github_blueprint, github
from flask_dance.contrib.facebook import make_facebook_blueprint, facebook

from eventTrackerApp import app,csrf
from eventTrackerApp.forms import RegistrationForm, LoginForm, ContactUsForm as ContactForm
from eventTrackerApp.models import LGA, Attendee, Category, Category, ContactUs, Event, State, db,User, Organizer
from datetime import datetime
 

PAYSTACK_SECRET_KEY = "sk_test_6ad088b0fe5d9997dd106ba0d0758c1a7c705291"


# @app.route('/search-events', methods=['POST'])
# def search_events():
#     data = request.get_json()

#     query = Event.query

#     # Text search
#     if data.get('search'):
#         query = query.filter(
#             or_(
#                 Event.title.ilike(f"%{data['search']}%"),
#                 Event.description.ilike(f"%{data['search']}%")
#             )
#         )

#     # Category
#     if data.get('category'):
#         query = query.filter(Event.category_id == data['category'])

#     # Location (State)
#     if data.get('location'):
#         query = query.filter(Event.state_id == data['location'])

#     # Price
#     if data.get('price') == 'free':
#         query = query.filter(Event.price == 0)
#     elif data.get('price') == 'paid':
#         query = query.filter(Event.price > 0)

#     events = query.all()

#     return jsonify([
#         {
#             'id': e.id,
#             'title': e.title,
#             'description': e.description[:100] + '...',
#             'start_date': e.start_date.strftime('%b %d, %Y'),
#             'end_date': e.end_date.strftime('%b %d, %Y'),
#             'time': e.time.strftime('%I:%M %p'),
#             'venue': e.venue,
#             'state': e.state.state_name,
#             'image': e.image_url
#         }
#         for e in events
#     ])




@app.get('/')
def home_page():
    categories = Category.query.all()
    states = State.query.all()
    organizers = Organizer.query.all() 
    print("ORGANIZERS =", organizers)  

    today = datetime.now()

    # Ongoing events
    ongoing_events = Event.query.filter(
        Event.start_date <= today,
        Event.end_date >= today
    ).order_by(Event.start_date).all()

    # Upcoming events
    upcoming_events = Event.query.filter(
        Event.start_date > today
    ).order_by(Event.start_date).all()

    # Concluded events
    concluded_events = Event.query.filter(
        Event.end_date < today
    ).order_by(Event.start_date.desc()).all()

    events = Event.query.order_by(Event.start_date.desc()).all()
    # print("EVENTS =", events)

    if session.get('useronline') != None:
        user = db.session.query(User).get(session['useronline'])
    else:
        user=None

    organizer_id = session.get('organizeronline')
    organizer = None

    if organizer_id:
        organizer = Organizer.query.get(organizer_id)

    
    return render_template(
        'user/index.html', 
        states=states, 
        categories=categories,
        organizers=organizers,
        user=user, 
        organizer=organizer,
        events=events,
        ongoing_events=ongoing_events,
        upcoming_events=upcoming_events,
        concluded_events=concluded_events
        )

@app.route('/contact_us/', methods=['GET', 'POST'])
def contact_us():
    form = ContactForm()

    if form.validate_on_submit():
        contact_us_inf = ContactUs(
            name=form.name.data,
            email=form.email.data,
            subject=form.subject.data,
            message=form.message.data
        )

        db.session.add(contact_us_inf)
        db.session.commit()

        flash('Your message has been sent successfully!', 'success')
        return redirect(url_for('contact_us'))

    elif form.is_submitted():
        flash('Please correct the errors below.', 'danger')

    return render_template('user/contact_us.html', form=form)



@app.get('/browse/event')
def browse_event():

    today = datetime.now()

    # Ongoing events
    ongoing_events = Event.query.filter(
        Event.start_date <= today,
        Event.end_date >= today
    ).order_by(Event.start_date).all()

    # Upcoming events
    upcoming_events = Event.query.filter(
        Event.start_date > today
    ).order_by(Event.start_date).all()

    # Concluded events
    concluded_events = Event.query.filter(
        Event.end_date < today
    ).order_by(Event.start_date.desc()).all()

    return render_template('user/browse_events.html', ongoing_events=ongoing_events, upcoming_events=upcoming_events, concluded_events=concluded_events)
@app.route('/user/profile/')
def user_profile():
  
    if session.get('useronline') is None:
        flash('You must be logged in to view your profile', 'errormsg')
        return redirect(url_for('login_as'))

    user = User.query.get_or_404(session['useronline'])

    return render_template('user/profile.html', user=user)





@app.route('/user/edit/profile/', methods=['GET', 'POST'])
@csrf.exempt  
def user_edit_profile():

    if session.get('useronline') is None:
        flash('You must be logged in to view your profile', 'errormsg')
        return redirect(url_for('login_as'))

    user = User.query.get_or_404(session['useronline'])

    states = State.query.order_by(State.state_name).all()
    lgas = LGA.query.order_by(LGA.lga_name).all()

    if request.method == 'POST':

        user.first_name = request.form.get('first_name') or None
        user.last_name  = request.form.get('last_name') or None
        user.email      = request.form.get('email') or None
        user.phone      = request.form.get('phone') or None
        user.gender     = request.form.get('gender') or None
        user.address    = request.form.get('address') or None
        user.state_id   = request.form.get('state_id') or None
        user.lga_id     = request.form.get('lga_id') or None

        file = request.files.get('profile_pic')

        if file and file.filename:
            filename = secure_filename(file.filename) 
            save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(save_path)
            user.profile_pic = filename

        db.session.commit()

        flash('Profile updated successfully', 'success')
        return redirect(url_for('user_profile'))

    return render_template(
        'user/edit_profile.html',
        user=user,
        states=states,
        lgas=lgas
    )


@app.get('/user/dashboard/')
def user_dashboard():
    if session.get('useronline') is None:
        flash('You must be logged in to view dashboard page', category='errormsg')
        return redirect(url_for('login_as'))

    user = User.query.get(session['useronline'])
    today = date.today()

    # Total events
    total_events = Event.query.count()

    # Upcoming events
    upcoming_events = Event.query.filter(
        Event.start_date > today
    ).count()

    # Ongoing events
    ongoing_events = Event.query.filter(
        and_(
            Event.start_date <= today,
            Event.end_date >= today
        )
    ).count()

    # Concluded events
    concluded_events = Event.query.filter(
        Event.end_date < today
    ).count()

    user_id = session.get('useronline')

    if not user_id:
        flash('Please login to continue', 'danger')
        return redirect(url_for('login'))

    # Fetch ONLY this user's attendee records
    attendees = (
        db.session.query(Attendee)
        .join(Event)
        .filter(Attendee.user_id == user_id)
        .all()
    )

    

    return render_template(
        'user/user_dashboard.html',
        user=user,
        total_events=total_events,
        upcoming_events=upcoming_events,
        ongoing_events=ongoing_events,
        concluded_events=concluded_events,
        attendees=attendees
    )

@app.get('/user/events/')
def user_events():

    user_id = session.get('useronline')

    if not user_id:
        flash('Please login to continue', 'danger')
        return redirect(url_for('login'))

    # Fetch ONLY this user's attendee records
    attendees = (
        db.session.query(Attendee)
        .join(Event)
        .filter(Attendee.user_id == user_id)
        .all()
    )
    

    return render_template('user/user_events.html', attendees=attendees)

@app.get('/about/')
def about_us():
    return render_template('user/about_page.html')


@app.get('/signup/as/')
def signup_as():
    return render_template('user/signup_as.html')

@app.get('/login/as/')
def login_as():
    return render_template('user/login_as.html')


@app.route('/user/register/', methods=['GET', 'POST'])
def user_register():
    regform = RegistrationForm()

    if request.method == 'GET':
        # Pass OAuth URLs to reg.html for social registration
        return render_template(
            'user/reg.html',
            regform=regform,
            google_url=url_for('google.login'),
            github_url=url_for('github.login'),
            facebook_url=url_for('facebook.login')
        )
    else:
        if regform.validate_on_submit():
            fname = regform.fname.data
            lname = regform.lname.data
            email = regform.email.data
            password = regform.password.data
            to_bestored = generate_password_hash(password)

            # Check if email already exists
            if User.query.filter_by(email=email).first():
                flash('Email is taken', category='errormsg')
                return redirect(url_for('user_register'))

            reg_data = User(first_name=fname, last_name=lname, email=email, password=to_bestored)
            try:
                db.session.add(reg_data)
                db.session.commit()
                flash('An account has been created for you', category='msg')
                return redirect(url_for('user_login'))
            except Exception:
                flash('Registration failed', category='errormsg')
                return redirect(url_for('user_register'))
        else:
            # Pass OAuth URLs to reg.html for social registration
            return render_template(
                'user/reg.html',
                regform=regform,
                google_url=url_for('google.login'),
                github_url=url_for('github.login'),
                facebook_url=url_for('facebook.login')
            )


# Setup OAuth blueprints (use your actual client IDs and secrets from the respective developer consoles)
google_bp = make_google_blueprint(client_id="YOUR_REAL_GOOGLE_CLIENT_ID", client_secret="YOUR_REAL_GOOGLE_CLIENT_SECRET", redirect_to="google_login")
github_bp = make_github_blueprint(client_id="YOUR_REAL_GITHUB_CLIENT_ID", client_secret="YOUR_REAL_GITHUB_CLIENT_SECRET", redirect_to="github_login")
facebook_bp = make_facebook_blueprint(client_id="YOUR_REAL_FACEBOOK_CLIENT_ID", client_secret="YOUR_REAL_FACEBOOK_CLIENT_SECRET", redirect_to="facebook_login")

app.register_blueprint(google_bp, url_prefix="/login")
app.register_blueprint(github_bp, url_prefix="/login")
app.register_blueprint(facebook_bp, url_prefix="/login")

@app.route('/login/google/')
def google_login():
    if not google.authorized:
        return redirect(url_for("google.login"))
    resp = google.get("/oauth2/v2/userinfo")
    if resp.ok:
        info = resp.json()
        email = info["email"]
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(first_name=info.get("given_name", ""), last_name=info.get("family_name", ""), email=email, password="")
            db.session.add(user)
            db.session.commit()
        session['useronline'] = user.user_id
        flash('Logged in with Google', 'msg')
        return redirect(url_for('user_dashboard'))
    flash('Google login failed', 'errormsg')
    return redirect(url_for('login'))

@app.route('/login/github/')
def github_login():
    if not github.authorized:
        return redirect(url_for("github.login"))
    resp = github.get("/user")
    if resp.ok:
        info = resp.json()
        email = info.get("email")
        if not email:
            # Github may not provide email, handle accordingly
            flash('Github did not provide an email address', 'errormsg')
            return redirect(url_for('login'))
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(first_name=info.get("name", ""), last_name="", email=email, password="")
            db.session.add(user)
            db.session.commit()
        session['useronline'] = user.user_id
        flash('Logged in with Github', 'msg')
        return redirect(url_for('user_dashboard'))
    flash('Github login failed', 'errormsg')
    return redirect(url_for('login'))

@app.route('/login/facebook/')
def facebook_login():
    if not facebook.authorized:
        return redirect(url_for("facebook.login"))
    resp = facebook.get("/me?fields=id,name,email,first_name,last_name")
    if resp.ok:
        info = resp.json()
        email = info.get("email")
        if not email:
            flash('Facebook did not provide an email address', 'errormsg')
            return redirect(url_for('login'))
        user = User.query.filter_by(email=email).first()
        if not user:
            user = User(first_name=info.get("first_name", ""), last_name=info.get("last_name", ""), email=email, password="")
            db.session.add(user)
            db.session.commit()
        session['useronline'] = user.user_id
        flash('Logged in with Facebook', 'msg')
        return redirect(url_for('user_dashboard'))
    flash('Facebook login failed', 'errormsg')
    return redirect(url_for('login'))

@app.route('/user/login/', methods=['GET','POST'])
def user_login():
    logform = LoginForm()
    if request.method == 'GET':
        return render_template('user/login.html', logform=logform)
    else:
        if logform.validate_on_submit():
            #retrieve form data
            email = logform.email.data
            password = logform.password.data
            record = User.query.filter(User.email==email).first()
            if record: #email is correct, check the password
                stored_hash = record.password
                userid= record.user_id
                check = check_password_hash(stored_hash,password) #return true if the password in the db (hashed format) 
                                                                   #is possible with the one coing from the form, otherwise return false
                if check: # email password correct
                    session['useronline']= userid
                    flash('You are logged in', category='msg')
                    return redirect(url_for('user_dashboard'))
                else: #password no correct
                    flash('The password ids not correct', category='errormsg')
                    return redirect(url_for('user_login'))
            else: #email is not correct
                flash('The email address is not correct', category='errormsg')
                return redirect(url_for('user_login'))
        else:
            return render_template('user/login.html', logform=logform)
        

@app.route('/events/<int:event_id>/register', methods=['GET', 'POST'])
def register_event(event_id):
    # -----------------------
    # 1. User must be logged in
    # -----------------------
    if 'useronline' not in session:
        flash("Please log in to register for this event.", "warning")
        return redirect(url_for('user_login', next=request.url))

    user = User.query.get(session['useronline'])
    if not user:
        session.pop('useronline', None)
        flash("Session expired. Please log in again.", "danger")
        return redirect(url_for('user_login'))

    # -----------------------
    # 2. Fetch event
    # -----------------------
    event = Event.query.get_or_404(event_id)

    # -----------------------
    # 3. Prevent duplicate registration
    # -----------------------
    existing = Attendee.query.filter_by(
        user_id=user.user_id,
        event_id=event.event_id
    ).first()

    if existing:
        flash("You have already registered for this event.", "info")
        # Redirect to confirm payment page if already registered
        return redirect(url_for('confirm_payment', booking_ref=existing.booking_ref))

    # -----------------------
    # 4. Handle POST
    # -----------------------
    if request.method == 'POST':
        tickets_qty = int(request.form.get('tickets_qty', 1))
        phone = request.form.get('phone')

        booking_ref = f"EVT-{uuid.uuid4().hex[:8].upper()}"
        total_amount = event.price * tickets_qty

        new_attendee = Attendee(
            user_id=user.user_id,
            event_id=event.event_id,
            full_name=f"{user.first_name} {user.last_name}",
            email=user.email,
            phone=phone,
            tickets_qty=tickets_qty,
            payment_status='pending',  # Will be updated after Paystack payment
            registered_at=datetime.utcnow(),
            booking_ref=booking_ref
        )

        db.session.add(new_attendee)
        db.session.commit()

        flash("Registration successful! Proceed to payment.", "success")

        # Redirect to confirm payment page
        return redirect(url_for(
            'confirm_payment',
            booking_ref=new_attendee.booking_ref
        ))

    # -----------------------
    # 5. Render registration form
    # -----------------------
    return render_template(
        'user/register_event.html',
        event=event,
        user=user
    )
@app.route('/attendee/<booking_ref>/confirm', methods=['GET'])
def confirm_payment(booking_ref):
    # Fetch attendee by booking_ref
    attendee = Attendee.query.filter_by(booking_ref=booking_ref).first_or_404()
    event = attendee.event
    total_amount = event.price * attendee.tickets_qty

    return render_template(
        'user/confirm_payment.html',
        attendee=attendee,
        event=event,
        total_amount=total_amount
    )


@app.route('/pay/<string:booking_ref>', methods=['GET'])
def pay_with_paystack(booking_ref):
    # Fetch the attendee
    attendee = Attendee.query.filter_by(booking_ref=booking_ref).first_or_404()
    event = attendee.event

    # Calculate total in kobo (Paystack works with smallest currency unit)
    total_amount = int(attendee.tickets_qty * event.price * 100)

    # Prepare data for Paystack
    headers = {
        "Authorization": f"Bearer {PAYSTACK_SECRET_KEY}",
        "Content-Type": "application/json"
    }

    data = {
        "email": attendee.email,
        "amount": total_amount,
        "reference": attendee.booking_ref,
        "currency": "NGN",
        "callback_url": url_for('payment_callback', booking_ref=attendee.booking_ref, _external=True),
        "metadata": {
            "full_name": attendee.full_name,
            "tickets_qty": attendee.tickets_qty,
            "event_title": event.title
        }
    }

    # Initialize transaction
    response = requests.post("https://api.paystack.co/transaction/initialize", json=data, headers=headers)
    res_data = response.json()

    if res_data['status']:
        # Redirect user to Paystack payment page
        return redirect(res_data['data']['authorization_url'])
    else:
        flash("Unable to initiate payment. Please try again.", "danger")
        return redirect(url_for('confirm_payment', booking_ref=attendee.booking_ref))
    

# -------------------------------
# Step 2: Paystack callback route
# -------------------------------
@app.route('/paystack/callback/<string:booking_ref>', methods=['GET'])
def payment_callback(booking_ref):
    """
    Paystack redirects here after payment.
    Verify the transaction and update Attendee.payment_status
    """
    attendee = Attendee.query.filter_by(booking_ref=booking_ref).first_or_404()
    event = attendee.event

    try:
        headers = {
            "Authorization": f"Bearer {PAYSTACK_SECRET_KEY}",
            "Content-Type": "application/json"
        }
        url = f"https://api.paystack.co/transaction/verify/{booking_ref}"
        response = requests.get(url, headers=headers)
        res_data = response.json()

        if res_data.get('status') and res_data['data']['status'] == 'success':
            # Payment successful
            attendee.payment_status = 'paid'
            db.session.commit()

            flash("Payment successful! Your registration is confirmed.", "success")
            return redirect(url_for('booking_confirmation', booking_ref=attendee.booking_ref))
        else:
            # Payment failed
            attendee.payment_status = 'failed'
            db.session.commit()
            flash("Payment failed. Please try again.", "danger")
            return redirect(url_for('confirm_payment', booking_ref=attendee.booking_ref))

    except Exception as e:
        flash(f"Payment verification error: {e}", "danger")
        return redirect(url_for('confirm_payment', booking_ref=attendee.booking_ref))


# -------------------------------
# Booking confirmation page
# -------------------------------
@app.route('/booking/confirmation/<string:booking_ref>', methods=['GET'])
def booking_confirmation(booking_ref):
    attendee = Attendee.query.filter_by(booking_ref=booking_ref).first_or_404()
    event = attendee.event
    user = User.query.get(session.get('useronline')) if 'useronline' in session else None

    return render_template(
        'user/booking_confirmation.html',
        attendee=attendee,
        event=event,
        user=user
    )
        

@app.route('/event/delete/<int:event_id>', methods=['POST'])
def user_delete_event(event_id):
    # logged-in user id
    user_id = session.get('useronline')

    if not user_id:
        flash("Please log in first.", "danger")
        return redirect(url_for('user_login'))

    # fetch event
    event = Event.query.get_or_404(event_id)

    # ownership check (USER owns event)
    if event.user_id != user_id:
        flash("You are not authorized to delete this event.", "danger")
        return redirect(url_for('user_dashboard'))

    # delete event
    db.session.delete(event)
    db.session.commit()

    flash("Event deleted successfully.", "success")
    return redirect(url_for('user_dashboard'))


@app.route('/search/events')
def search_events():
    query = request.args.get('q', '').strip()

    print("SEARCH QUERY:", query)  # DEBUG

    if not query:
        return jsonify([])

    events = Event.query.filter(
        Event.title.ilike(f"%{query}%")
    ).order_by(Event.start_date.asc()).limit(10).all()

    results = []
    for event in events:
        results.append({
            'id': event.event_id,
            'name': event.title,
            'start_date': event.start_date.strftime('%d %b %Y') if event.start_date else '',
            'end_date': event.end_date.strftime('%d %b %Y') if event.end_date else ''
        })

    return jsonify(results)




@app.route('/logout/')
def logout_page():
    session.pop('useronline', None)
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('home_page'))
    
    

            
           

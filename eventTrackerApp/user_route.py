from flask import render_template,redirect,request,session,flash,url_for, jsonify
from sqlalchemy import or_
from werkzeug.security import generate_password_hash,check_password_hash

from flask_dance.contrib.google import make_google_blueprint, google
from flask_dance.contrib.github import make_github_blueprint, github
from flask_dance.contrib.facebook import make_facebook_blueprint, facebook

from eventTrackerApp import app
from eventTrackerApp.forms import RegistrationForm, LoginForm, ContactUsForm as ContactForm
from eventTrackerApp.models import Category, Category, ContactUs, Event, State, db,User, Organizer
from datetime import datetime
 


@app.route('/search-events', methods=['POST'])
def search_events():
    data = request.get_json()

    query = Event.query

    # Text search
    if data.get('search'):
        query = query.filter(
            or_(
                Event.title.ilike(f"%{data['search']}%"),
                Event.description.ilike(f"%{data['search']}%")
            )
        )

    # Category
    if data.get('category'):
        query = query.filter(Event.category_id == data['category'])

    # Location (State)
    if data.get('location'):
        query = query.filter(Event.state_id == data['location'])

    # Price
    if data.get('price') == 'free':
        query = query.filter(Event.price == 0)
    elif data.get('price') == 'paid':
        query = query.filter(Event.price > 0)

    events = query.all()

    return jsonify([
        {
            'id': e.id,
            'title': e.title,
            'description': e.description[:100] + '...',
            'start_date': e.start_date.strftime('%b %d, %Y'),
            'end_date': e.end_date.strftime('%b %d, %Y'),
            'time': e.time.strftime('%I:%M %p'),
            'venue': e.venue,
            'state': e.state.state_name,
            'image': e.image_url
        }
        for e in events
    ])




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

    
    return render_template(
        'user/index.html', 
        states=states, 
        categories=categories,
        organizers=organizers,
        user=user, 
        events=events,
        ongoing_events=ongoing_events,
        upcoming_events=upcoming_events,
        concluded_events=concluded_events
        )

@app.route('/contact_us/', methods=['GET', 'POST'])
def contact_us():
    form = ContactForm()

    if form.validate_on_submit():
        name = form.name.data
        email = form.email.data
        subject = form.subject.data
        message = form.message.data

        # Insert into database
        contact_us_inf = ContactUs(
            name=name,
            email=email,
            subject=subject,
            message=message
        )

        db.session.add(contact_us_inf)
        db.session.commit()

        flash('Your message has been sent successfully!', 'success')
        return redirect(url_for('contact_us'))  # prevents resubmission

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

@app.get('/user/dashboard/')
def user_dashboard():
    if session.get('useronline') != None:

        user = User.query.get(session['useronline'])
        return render_template('user/user_dashboard.html',user=user)
    else:
        flash('You must be logged in to view dashboard page', category='errormsg')
        return redirect(url_for('login'))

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



@app.route('/logout/')
def logout_page():
    session.pop('useronline', None)
    flash('You have been logged out successfully.', 'info')
    return redirect(url_for('home_page'))
    
    

            
           

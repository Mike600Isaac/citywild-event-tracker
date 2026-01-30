from functools import wraps
import os
from unicodedata import category

from flask import render_template,redirect,request,session,flash,url_for
from werkzeug.security import generate_password_hash,check_password_hash

from datetime import datetime

from werkzeug.utils import secure_filename

from eventTrackerApp import app, csrf
from eventTrackerApp.forms import OrgRegistrationForm, OrgLoginForm,CreateEventForm,OrgEditProfileForm, ChangePasswordForm
from eventTrackerApp.models import LGA, db,Organizer,State,Category, Event, User


UPLOAD_FOLDER= os.path.join('static', 'event_images')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER


@app.route('/organizer/reg/', methods=['GET','POST'])
def org_reg():
    regform = OrgRegistrationForm()

    if request.method=='GET':
        return render_template('organizer/reg.html',regform=regform)
    else:
        if regform.validate_on_submit():
            org_name= regform.organization_name.data
            orgcontact_phone= regform.contact_phone.data
            org_email= regform.contact_email.data
            org_password= regform.password.data
            to_bestored = generate_password_hash(org_password)
            

            # inserting into class user of models in the db
            reg_data = Organizer(organization_name=org_name,contact_phone=orgcontact_phone,contact_email=org_email,password=to_bestored)
            try:
                db.session.add(reg_data)
                db.session.commit()
                flash('An account has been created for you', category='msg')

                return redirect(url_for('org_login'))
            except:
                flash('Email is taken',category='errormsg')
                return redirect(url_for('org_reg'))
        else:
            return render_template('organizer/reg.html',regform=regform)
        
def org_login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'organizeronline' not in session:
            flash('Please log in to continue', 'errormsg')
            return redirect(url_for('org_login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/org/dashboard/')
@org_login_required
def org_dashboard():
    
    now = datetime.utcnow()  # or datetime.now() if your DB stores local time
    organizer_id = session.get('organizeronline')

    # Ongoing: start_date <= now <= end_date
    ongoing_count = Event.query.filter(
        Event.organizer_id == organizer_id,
        Event.start_date <= now,
        Event.end_date >= now
    ).count()

    # Upcoming: start_date > now
    upcoming_count = Event.query.filter(
        Event.organizer_id == organizer_id,
        Event.start_date > now
    ).count()

    # Concluded: end_date < now
    concluded_count = Event.query.filter(
        Event.organizer_id == organizer_id,
        Event.end_date < now
    ).count()


    if not organizer_id:
        flash('Please log in first', 'errormsg')
        return redirect(url_for('org_login'))

    events = Event.query.filter_by(organizer_id=organizer_id).all()
    total_events = Event.query.filter_by(organizer_id=organizer_id).count()
    print(events)

    return render_template(
        'organizer/org_dashboard.html',
        events=events,
        total_events=total_events,
        ongoing_count=ongoing_count,
        upcoming_count=upcoming_count,
        concluded_count=concluded_count
    )

@app.get('/org/my/events/')
def org_my_events():

    organizer_id = session.get('organizeronline')

    events = Event.query.filter_by(organizer_id=organizer_id).all()
    return render_template('organizer/org_events.html', events=events)



@app.route('/create-event/', methods=['GET', 'POST'])
def create_event():
    form = CreateEventForm()

    # Fetch categories from DB
    categories = Category.query.all()
    form.category.choices = [(c.category_id, c.category_name) for c in categories]  # ID = value, name = label


    # Fetch Locations (States) from DB
    locations = State.query.all()
    form.location.choices = [(l.state_id, l.state_name) for l in locations]

    # Fetch  LGAs from DB
    lgas = LGA.query.all()
    form.lgas.choices = [(lg.lga_id, lg.lga_name) for lg in lgas]

    organizer_id = session.get('organizeronline')
    if not organizer_id:
        flash("Please login as organizer", "danger")
        return redirect(url_for('org_login'))

    organizer = Organizer.query.get(int(organizer_id))
    if not organizer:
        flash("Organizer not found", "danger")
        return redirect(url_for('org_login'))

    if form.validate_on_submit():
        # Handle image
        image_file = None
        if form.image.data:
            filename = secure_filename(form.image.data.filename)
            image_path = os.path.join(app.root_path, 'static/uploads', filename)
            os.makedirs(os.path.dirname(image_path), exist_ok=True)
            form.image.data.save(image_path)
            image_file = filename

        # --- Corrected part for State ---
        # Assign the integer foreign key directly
        selected_state_id = form.location.data  # this is an integer



        # Create Event
        new_event = Event(
            title=form.title.data,
            start_date=form.start_date.data,
            end_date=form.end_date.data,
            time=form.time.data,
            lga_id=form.lgas.data,
            # lgas= form.lgas.data,
            state_id=selected_state_id,   # <-- assign foreign key, not relationship
            venue=form.venue.data,
            category_id=form.category.data,  # leave as is
            price=form.price.data,
            description=form.description.data,
            image_url=image_file,
            organizer=organizer
        )

        db.session.add(new_event)
        db.session.commit()
        flash("Event created successfully!", "success")
        return redirect(url_for('list_events'))

    return render_template('user/create_event.html', form=form)
 


@app.route('/edit/event/<int:event_id>', methods=['GET', 'POST'])
def edit_event(event_id):
    organizer_id= session.get('organizeronline')
    ev = Organizer.query.get(organizer_id)
    if not ev:
        flash("Please login as organizer", "danger")
        return redirect(url_for('org_login'))
    event = Event.query.get_or_404(event_id)
    
    if event.organizer_id != organizer_id:
        flash("You are not authorized to edit this event.", "danger")
        return redirect(url_for('organizer_events'))
    form = CreateEventForm(obj=event)

    # Pre-fill the form with apartment data

    if request.method == "GET":
        try:
            form.title.data = event.title
            form.date.data = event.date
            form.category.data = event.category_id
            form.location.data = event.state_id
            form.venue.data = event.venue
            form.description.data = event.description
        
        except Exception as e:
            flash("Error loading event data: " + str(e), "danger")
            return redirect(url_for('organizer_events'))
        
        form.price.data = event.price

    categories = Category.query.all()
    form.category.choices = [(c.category_id, c.category_name) for c in categories]  # ID = value, name = label

    states = State.query.all()
    form.location.choices = [(l.state_id, l.state_name) for l in states]


    if form.validate_on_submit():
        event.title = form.title.data
        event.date = form.date.data
        event.category_id = form.category.data
        event.state_id = form.location.data
        event.venue = form.venue.data
        event.description = form.description.data
        event.price = form.price.data

        # Handle image upload if a new image is provided
        if form.image.data:
            filename = secure_filename(form.image.data.filename)
            image_path = os.path.join(app.root_path, 'static/uploads', filename)
            os.makedirs(os.path.dirname(image_path), exist_ok=True)
            form.image.data.save(image_path)
            event.image_url = filename

        db.session.commit()
        flash("Event updated successfully!", "success")
        return redirect(url_for('org_dashboard'))
    
    return render_template(
                        'organizer/edit_event.html',
                        form=form, event=event,
                        categories=categories, 
                        states=states
                        )

@app.route('/organizer_events/')
def organizer_events():
    organizer_id = session.get('organizeronline')
    if not organizer_id:
        flash("Please login as organizer", "danger")
        return redirect(url_for('org_login'))

    events = Event.query.filter_by(organizer_id=organizer_id).all()
    events_data = []
    for e in events:
        events_data.append({
            'id': e.event_id,
            'title': e.title,
            'venue': e.venue,
            'category': e.category.category_name if e.category else None,
            'price': e.price,
            'description': e.description,
            'image_url': e.image_url
        })

    return render_template('organizer/org_events.html', events=events_data)


@app.get('/organizer/page/')
def org_page():
    return render_template('organizer/organizer_page.html')




@app.route('/org/login/', methods=['GET','POST'])
def org_login():
    logform = OrgLoginForm()

    if request.method == 'GET':
        return render_template('organizer/login.html', logform=logform)

    if logform.validate_on_submit():
        # Retrieve form data
        email = logform.email.data
        password = logform.password.data

        record = Organizer.query.filter(Organizer.contact_email == email).first()

        if record:
            stored_hash = record.password
            userid = record.organizer_id

            # Check password
            if check_password_hash(stored_hash, password):
                
                session['organizeronline'] = userid

                flash('You are logged in', category='msg')
                return redirect(url_for('org_dashboard'))
            else:
                flash('The password is not correct', category='errormsg')
        else:
            flash('The email address is not correct', category='errormsg')

    # If GET fails or form validation fails
    return render_template('organizer/login.html', logform=logform)

        


@app.route("/events/")
@org_login_required   # 🔐 IMPORTANT
def list_events():
    organizer_id = session.get('organizeronline')

    organizer = Organizer.query.get_or_404(organizer_id)
    events = organizer.events   # ✅ only this organizer’s events

    return render_template("user/events.html", events=events)


# @app.route('/event/delete/<int:event_id>', methods=['POST'])
# def delete_event(event_id):
#     organizer_id = session.get('organizeronline')

#     event = Event.query.get_or_404(event_id)

#     if event.organizer_id != organizer_id:
#         flash("You are not authorized to delete this Event.", "danger")
#         return redirect(url_for('list_events'))

#     db.session.delete(event)
#     db.session.commit()

#     flash("Event deleted successfully.", "success")
#     return redirect(url_for('list_events'))

@app.route('/org/profile/')
def org_profile():
    organizer_id = session.get('organizeronline')
    if not organizer_id:
        flash("Please login as organizer", "danger")
        return redirect(url_for('org_login'))

    organizer = Organizer.query.get_or_404(organizer_id)
    event = organizer.events
    print(len(event))
    return render_template('organizer/org_profile.html', organizer=organizer, event=event)

@app.route('/org/edit/profile/', methods=['GET', 'POST'])
def org_edit_profile():
    organizer_id = session.get('organizeronline')
    if not organizer_id:
        flash("Please login as organizer", "danger")
        return redirect(url_for('org_login'))

    organizer = Organizer.query.get_or_404(organizer_id)

    form = OrgEditProfileForm(obj=organizer)

    if form.validate_on_submit():
        # Update fields
        organizer.organization_name = form.organization_name.data
        organizer.contact_email = form.contact_email.data
        organizer.contact_phone = form.contact_phone.data
        organizer.bio = form.bio.data
        organizer.website = form.website.data

        # Handle logo upload
        if form.organization_logo.data:
            filename = secure_filename(form.organization_logo.data.filename)
            logo_path = os.path.join(app.root_path, 'static/org_images', filename)
            os.makedirs(os.path.dirname(logo_path), exist_ok=True)
            form.organization_logo.data.save(logo_path)
            organizer.organization_logo = filename

        db.session.commit()
        flash("Profile updated successfully.", "success")
        return redirect(url_for('org_profile'))

    return render_template('organizer/edit_org_profile.html', form=form, organizer=organizer)

@app.route('/organizer/change_password/', methods=['GET', 'POST'])
def org_change_password():
    form = ChangePasswordForm()
    organizer_id = session.get('organizeronline')
    organizer = Organizer.query.get_or_404(organizer_id)

    if form.validate_on_submit():
        if not check_password_hash(organizer.password, form.current_password.data):
            flash("Current password is incorrect", "danger")
            return redirect(url_for('org_change_password'))

        organizer.password = generate_password_hash(form.new_password.data)
        db.session.commit()

        flash("Password updated successfully", "success")
        return redirect(url_for('org_login'))

    return render_template('organizer/change_password.html', form=form)



@csrf.exempt
@app.route('/admin/event/delete/<int:event_id>', methods=['POST'])
@org_login_required
def org_delete_event(event_id):

    organizer_id = session.get('organizeronline')
    event = Event.query.get_or_404(event_id)

    if event.organizer_id != organizer_id:
        flash("You are not authorized to delete this Event.", "danger")
        return redirect(url_for('list_events'))

    db.session.delete(event)
    db.session.commit()

    flash("Event deleted successfully.", "success")
    return redirect(url_for('list_events'))  # ✅ admin route




# Organizer logout
@app.get('/org/logout/')
def org_logout():
    session.pop('organizeronline', None)
    flash('You have been logged out', 'msg')  # optional: add message
    return redirect(url_for('org_login'))  # redirect to organizer login page


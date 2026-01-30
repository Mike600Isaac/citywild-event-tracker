import datetime
from flask import Flask, current_app,render_template, url_for, request, flash, session, redirect
from werkzeug.utils import secure_filename
import os
from functools import wraps

from sqlalchemy import case, func

from eventTrackerApp import app,csrf
from eventTrackerApp.forms import AdminLoginForm, AdminProfileForm, ChangePasswordForm
from eventTrackerApp.models import db,Admin, User, Event, Organizer

def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if session.get('adminonline') is not None:
            return f(*args, **kwargs)
        flash('You need to be logged in as admin to view this page', category='adminerror')
        return redirect(url_for('admin_login'))
    return wrapper



# @app.route('/admin/login/', methods=['GET', 'POST'])
# def admin_login():
#     logform = AdminLoginForm()

#     if logform.validate_on_submit():
#         username = logform.email.data
#         password = logform.password.data

#         admin_deets = Admin.query.filter_by(admin_email=username).first()

#         if admin_deets and admin_deets.password == password:
#             session['adminonline'] = admin_deets.admin_id
#             admin_deets.last_login = datetime.datetime.utcnow()
#             db.session.commit()

#             flash('Login successful', 'adminmsg')
#             return redirect(url_for('admin_home'))

#         flash('Invalid login credentials', 'adminmsg')

#     # Debug: print errors if validation fails
#     if logform.errors:
#         print("Form errors:", logform.errors)

#     return render_template('admin/login.html', logform=logform)


@app.route('/admin/login/', methods=['GET', 'POST'])
def admin_login():
    logform = AdminLoginForm()
    if request.method == 'POST' and logform.validate_on_submit():
        username = logform.email.data
        password = logform.password.data
        print("USERNAME =", username)
        print(" PASSWORD =", password)
        
        admin_deets = Admin.query.filter_by(admin_email=username).first()
        print("ADMIN DETAILS =", admin_deets)

        if admin_deets:
            stored = admin_deets.password
            # plain-text comparison (passwords stored manually in DB)
            if stored == password:
                session['adminonline'] = admin_deets.admin_id
                return redirect(url_for('admin_home'))
            flash('Invalid login credentials', category='adminmsg')
        else:
            flash('Invalid login — check email', category='adminmsg')

        return render_template('admin/login.html', logform=logform)

    # GET or failed validation
    return render_template('admin/login.html', logform=logform)

@app.route('/admin_profile/')
def admin_profile():
    admin = Admin.query.first()
    print("ADMIN PROFILE =", admin)
    
    return render_template("admin/admin_profile.html", admin=admin)


# @app.route('/admin/login/', methods=['GET', 'POST'])
# def admin_login():
#     logform = AdminLoginForm()

#     if logform.validate_on_submit():
#         email = logform.email.data
#         password = logform.password.data

#         admin_deets = Admin.query.filter_by(admin_email=email).first()

#         if admin_deets and check_password_hash(admin_deets.password, password):
#             session['adminonline'] = admin_deets.admin_id
#             admin_deets.last_login = datetime.datetime.utcnow()
#             db.session.commit()

#             flash('Login successful', 'adminmsg')
#             return redirect(url_for('admin_home'))

#         flash('Invalid login credentials', 'adminmsg')

#     # Debug: print errors if validation fails
#     if logform.errors:
#         print("Form errors:", logform.errors)

#     return render_template('admin/login.html', logform=logform)


@app.route('/edit/admin_profile/', methods=['GET', 'POST'])
def edit_admin_profile():
    form = AdminProfileForm()

    # 1️⃣ Get admin ID from session
    admin_id = session.get('adminonline')

    # 2️⃣ If not logged in, redirect immediately
    if not admin_id:
        flash("You must be logged in to edit your profile", "danger")
        return redirect(url_for('admin_login'))

    # 3️⃣ Fetch admin object from database
    admin = Admin.query.get(admin_id)

    # 4️⃣ Pre-populate form on GET
    if request.method == 'GET':
        form.fname.data = admin.fname
        form.lname.data = admin.lname
        form.email.data = admin.admin_email
        form.phone.data = admin.phone
        form.address.data = admin.address
        form.about.data = admin.about
        # form.profile_picture.data = admin.profile_picture

    # 5️⃣ Update on POST
    if form.validate_on_submit():
        admin.fname = form.fname.data
        admin.lname = form.lname.data
        admin.admin_email = form.email.data
        admin.phone = form.phone.data
        admin.address = form.address.data
        admin.about = form.about.data
        # admin.profile_picture = admin.profile_picture  # default to existing picture

        # handle profile picture
        if form.profile_picture.data:
            file = form.profile_picture.data
            filename = secure_filename(file.filename)
            # upload_folder = os.path.join('static', 'admin_images')
            upload_folder = os.path.join(current_app.root_path, 'static', 'admin_images')
            os.makedirs(upload_folder, exist_ok=True)
            file.save(os.path.join(upload_folder, filename))
            admin.profile_picture = filename

        db.session.commit()
        flash("Profile updated successfully", "success")
        return redirect(url_for('admin_profile'))

    return render_template("admin/edit_profile.html", form=form)


@app.route('/admin/change-password/', methods=['GET', 'POST'])
def admin_change_password():
    form = ChangePasswordForm()
    admin = Admin.query.get(session['adminonline'])

    if form.validate_on_submit():
        # Check current password
        if admin.password != form.current_password.data:
            flash('Current password is incorrect', category='error')
        else:
            # Update password
            admin.password = form.new_password.data
            db.session.commit()
            flash('Password changed successfully!', category='success')
            return redirect(url_for('admin_home'))

    return render_template('admin/reset_password.html', form=form)



# Admin dashboard route
@app.route('/admin/dashboard/', methods=['GET'])
@login_required   
def admin_home():
    # print("ADMIN DASHBOARD LOADED")
    total_users = User.query.count()
    total_organizers = Organizer.query.count()
    total_events = Event.query.count()
    # event_list = Event.query.all()

    event_list = Event.query.all()
    organizers = {org.organizer_id: org.organization_name for org in Organizer.query.all()}
 

    return render_template('admin/admin_dashboard.html', total_users=total_users, total_organizers=total_organizers, total_events=total_events, event_list=event_list, organizers=organizers)

@app.route('/admin/manage/events/', methods=['GET'])
@login_required 
def manage_events():
    event_list = Event.query.all()
    organizers = {org.organizer_id: org.organization_name for org in Organizer.query.all()}
    return render_template('admin/manage_event.html', event_list=event_list, organizers=organizers)

@app.route('/admin/manage_organizers/', methods=['GET'])
@login_required
def manage_organizers():
    organizers_list = Organizer.query.all()

    # Query total events and active events only
    organizers_with_counts = (
        db.session.query(
            Organizer,
            func.count(Event.event_id).label('total_events'),
            func.count(case((Event.status == 'active', 1))).label('active_events')
        )
        .outerjoin(Event, Event.organizer_id == Organizer.organizer_id)
        .group_by(Organizer.organizer_id)
        .all()
    )

    return render_template(
        'admin/admin_page.html',
        organizers_list=organizers_list,
        organizers_with_counts=organizers_with_counts
    )


@app.route('/admin/manage_users/', methods=['GET'])
@login_required
def manage_users():
    users_lists = User.query.all()
    for users_list in users_lists:
    
        print("USERS LIST =", users_list.first_name)
   
    return render_template(
        'admin/manage_user.html',
        users_lists=users_lists
        
    )

# @csrf.exempt
# @app.route('/admin/organizer/delete/<int:organizer_id>', methods=['POST'])
# @login_required  # make sure only admin can do this
# def delete_organizer(organizer_id):
#     # Fetch the organizer from the database
#     organizer = Organizer.query.get_or_404(organizer_id)

#     db.session.delete(organizer)
#     db.session.commit()

#     flash(f"Organizer '{organizer.organization_name}' deleted successfully.", "success")
#     return redirect(url_for('manage_organizers'))


@csrf.exempt
@app.route('/admin/organizer/delete/<int:organizer_id>', methods=['POST'])
@login_required
def delete_organizer(organizer_id):

    organizer = Organizer.query.get_or_404(organizer_id)

    db.session.delete(organizer)
    db.session.commit()

    flash(
        f"Organizer '{organizer.organization_name}' and all their events were deleted.",
        "success"
    )
    return redirect(url_for('manage_organizers'))



@csrf.exempt
@app.route('/admin/user/delete/<int:user_id>', methods=['POST'])
@login_required  # make sure only admin can do this
def delete_user(user_id):
    # Fetch the organizer from the database
    user = User.query.get_or_404(user_id)

    db.session.delete(user)
    db.session.commit()

    flash(f"User '{user.first_name}' deleted successfully.", "success")
    return redirect(url_for('manage_users'))


def admin_login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'adminonline' not in session:
            flash("Admin login required", "danger")
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated



@csrf.exempt
@app.route('/admin/event/delete/<int:event_id>', methods=['POST'])
@admin_login_required
def admin_delete_event(event_id):

    event = Event.query.get_or_404(event_id)

    db.session.delete(event)
    db.session.commit()

    flash("Event deleted successfully.", "success")
    return redirect(url_for('manage_events'))  # ✅ admin route


# Admin logout
@app.get('/admin/logout/')
def admin_logout():
    session.pop('adminonline', None)
    return redirect(url_for('login'))

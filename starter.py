from eventTrackerApp import app


# return render_template('admin/admin_dashboard.html')

if __name__ == '__main__':
    app.run(port=8092,debug=True)
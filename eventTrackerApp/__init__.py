from flask import Flask
from flask_wtf import CSRFProtect
from flask_migrate import Migrate



csrf=CSRFProtect()

def create_app():
    from eventTrackerApp import config
    from eventTrackerApp.models import db
    app = Flask(__name__,instance_relative_config=True)
    app.config.from_pyfile('config.py', silent=True)
    app.config.from_object(config.DevelopmentConfig) 
    
    csrf .init_app(app) ##lazy-loading 
    db.init_app(app) ##lazy-loading
    Migrate(app,db)
    return app

app = create_app()

from eventTrackerApp import user_route,admin_route,org_route
from eventTrackerApp import models ##we want the init to be aware of our models so that it will be easy to import the model from anywhere else in this package


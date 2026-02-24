# class GeneralConfig:
#     SQLALCHEMY_TRACK_MODIFICATIONS=False

# class DevelopmentConfig(GeneralConfig):
#     SQLALCHEMY_DATABASE_URI="mysql+mysqlconnector://root@localhost/event_tracker_db"

# class TestConfig(GeneralConfig):
#     SQLALCHEMY_DATABASE_URI="mysql+mysqlconnector://root@localhost/event_tracker_db"


class GeneralConfig:
    SQLALCHEMY_TRACK_MODIFICATIONS = False

class DevelopmentConfig(GeneralConfig):
    SQLALCHEMY_DATABASE_URI = "sqlite:///app.db"
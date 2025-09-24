from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Activity(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    strava_id = db.Column(db.BigInteger, unique=True)
    name = db.Column(db.String(255))
    distance = db.Column(db.Float)  # meters
    moving_time = db.Column(db.Integer)  # seconds
    elapsed_time = db.Column(db.Integer)  # seconds
    total_elevation_gain = db.Column(db.Float)  # meters
    activity_type = db.Column(db.String(50))
    start_date = db.Column(db.DateTime)
    start_date_local = db.Column(db.DateTime)
    timezone = db.Column(db.String(50))
    average_speed = db.Column(db.Float)  # m/s

class LastSync(db.Model):
    id = db.Column(db.Integer, primary_key=True, default=1)
    last_sync_timestamp = db.Column(db.DateTime)
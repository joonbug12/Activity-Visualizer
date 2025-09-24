import os
from flask import Flask, jsonify, request
from flask_cors import CORS
from models import db, Activity, LastSync
from strava_client import StravaClient
from datetime import datetime, timedelta
import dateutil.parser
from sqlalchemy import func

app = Flask(__name__)

# Configure CORS to allow requests from your frontend
CORS(app, origins=["http://localhost:5173"], supports_credentials=True)

# Create data directory if it doesn't exist
basedir = os.path.abspath(os.path.dirname(__file__))
data_dir = os.path.join(basedir, 'data')
os.makedirs(data_dir, exist_ok=True)

# Database configuration
database_path = os.path.join(data_dir, 'activities.db')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{database_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# Initialize the database
with app.app_context():
    db.create_all()
    print("✅ Database initialized")

strava_client = StravaClient()

@app.route('/')
def home():
    return jsonify({'message': 'Backend is running!'})

@app.route('/api/refresh_activities', methods=['POST'])
def refresh_activities():
    print("=== REFRESH ACTIVITIES ENDPOINT CALLED ===")
    
    last_sync = LastSync.query.get(1)
    
    # For complete refresh, always start from the beginning
    after_date = datetime(2010, 1, 1)
    print(f"Fetching ALL activities after: {after_date}")

    # Get ALL activities with pagination
    activities_data = strava_client.get_all_activities(after=after_date)
    
    if activities_data:
        print(f"Processing {len(activities_data)} activities...")
        new_activity_count = 0
        
        # Sort by date to process newest first (optional)
        activities_data.sort(key=lambda x: x['start_date'], reverse=True)
        
        for activity_data in activities_data:
            activity = Activity.query.filter_by(strava_id=activity_data['id']).first()

            if not activity:
                # create new activity
                activity = Activity(
                    strava_id=activity_data['id'],
                    name=activity_data['name'],
                    distance=activity_data['distance'],
                    moving_time=activity_data['moving_time'],
                    elapsed_time=activity_data.get('elapsed_time', activity_data['moving_time']),
                    total_elevation_gain=activity_data.get('total_elevation_gain', 0),
                    activity_type=activity_data['type'],
                    start_date=dateutil.parser.parse(activity_data['start_date']),
                    start_date_local=dateutil.parser.parse(activity_data['start_date_local']),
                    timezone=activity_data['timezone'],
                    average_speed=activity_data.get('average_speed', 0)
                )
                db.session.add(activity)
                new_activity_count += 1

        # Update last sync to now
        if not last_sync:
            last_sync = LastSync(id=1, last_sync_timestamp=datetime.utcnow())
            db.session.add(last_sync)
        else:
            last_sync.last_sync_timestamp = datetime.utcnow()
        
        db.session.commit()
        print(f"=== SUCCESS: Added {new_activity_count} new activities ===")

        return jsonify({'message': f'Successfully added {new_activity_count} activities (had {len(activities_data)} total)'})
    else:
        return jsonify({'error': 'Failed to fetch activities from Strava'}), 500

@app.route('/api/activities')
def get_activities():
    activities = Activity.query.order_by(Activity.start_date.desc()).all()
    return jsonify([{
        'id': a.id,
        'name': a.name,
        'distance': a.distance,
        'moving_time': a.moving_time,
        'start_date': a.start_date.isoformat() if a.start_date else None
    } for a in activities])

@app.route('/api/weekly_summary')
def get_weekly_summary():
    # Get the start of week (Monday)
    def get_week_start(date):
        if isinstance(date, str):
            # Convert string to datetime if needed
            date = datetime.strptime(date, '%Y-%m-%d')
        return date - timedelta(days=date.weekday())
    
    # Query to get weekly distance
    result = db.session.query(
        func.date(Activity.start_date_local).label('date'),
        func.sum(Activity.distance).label('total_distance')
    ).filter(Activity.activity_type == "Run").group_by(
        func.strftime('%Y-%W', Activity.start_date_local)
    ).order_by('date').all()

    # Format the results
    weekly_data = []
    for row in result:
        if row.date:  # Check if date is not None
            week_start = get_week_start(row.date)
            weekly_data.append({
                'week_start': week_start.isoformat(),
                'total_distance': row.total_distance or 0,
                'week_number': week_start.isocalendar()[1]
            })

    return jsonify(weekly_data)

@app.route('/api/cleanup_activities', methods=['POST'])
def cleanup_activities():
    """Temporary endpoint to clear all activities"""
    try:
        # Delete all activities
        Activity.query.delete()
        
        # Reset last sync
        LastSync.query.delete()
        last_sync = LastSync(id=1, last_sync_timestamp=datetime(2010, 1, 1))
        db.session.add(last_sync)
        
        db.session.commit()
        return jsonify({'message': 'All activities cleared. Database is now empty.'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500
    
if __name__ == '__main__':
    app.run(port=8000, debug=True)
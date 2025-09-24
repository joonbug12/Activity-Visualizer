import os
from dotenv import load_dotenv
import requests

load_dotenv()

access_token = os.getenv('STRAVA_ACCESS_TOKEN')
print(f"Access token: {access_token}")

# Test the Strava API directly
headers = {'Authorization': f'Bearer {access_token}'}
response = requests.get('https://www.strava.com/api/v3/athlete/activities?per_page=5', headers=headers)

print(f"Status code: {response.status_code}")
if response.status_code == 200:
    activities = response.json()
    print(f"Found {len(activities)} activities")
    for activity in activities:
        print(f"- {activity['name']}: {activity['distance']} meters on {activity['start_date_local']}")
else:
    print(f"Error: {response.text}")
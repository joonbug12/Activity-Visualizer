import requests
import os
from datetime import datetime
import time

class StravaClient:
    def __init__(self):
        self.client_id = os.getenv('STRAVA_CLIENT_ID')
        self.client_secret = os.getenv('STRAVA_CLIENT_SECRET')
        self.access_token = os.getenv('STRAVA_ACCESS_TOKEN')
        self.refresh_token = os.getenv('STRAVA_REFRESH_TOKEN')
        self.base_url = "https://www.strava.com/api/v3"
        
    def get_all_activities(self, after=None):
        """Get ALL activities with pagination"""
        if not self.access_token:
            print("❌ No valid access token found")
            return None
            
        all_activities = []
        page = 1
        per_page = 200  # Max allowed by Strava
        
        while True:
            print(f"📄 Fetching page {page}...")
            
            headers = {'Authorization': f'Bearer {self.access_token}'}
            params = {'per_page': per_page, 'page': page}
            if after:
                params['after'] = int(after.timestamp())
                
            try:
                response = requests.get(
                    f"{self.base_url}/athlete/activities",
                    headers=headers,
                    params=params,
                    timeout=30
                )
                
                if response.status_code == 200:
                    activities = response.json()
                    if not activities:  # Empty list means no more activities
                        print("✅ Reached the end of activities")
                        break
                        
                    all_activities.extend(activities)
                    print(f"✅ Page {page}: Got {len(activities)} activities")
                    
                    # If we got fewer than requested, we've reached the end
                    if len(activities) < per_page:
                        print("✅ All pages retrieved")
                        break
                    
                    page += 1
                    
                    # Be nice to Strava's API - small delay between requests
                    time.sleep(1)
                    
                else:
                    print(f"❌ Error on page {page}: {response.status_code}")
                    break
                    
            except Exception as e:
                print(f"❌ Exception: {e}")
                break
        
        print(f"🎉 Successfully retrieved {len(all_activities)} total activities")
        return all_activities
    
    def get_activities(self, after=None):
        return self.get_all_activities(after)
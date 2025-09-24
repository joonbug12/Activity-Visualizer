import requests
import webbrowser
import os
import sys
from flask import Flask, request
import threading
import time
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Get credentials from environment variables
CLIENT_ID = os.getenv('STRAVA_CLIENT_ID')
CLIENT_SECRET = os.getenv('STRAVA_CLIENT_SECRET')
REDIRECT_URI = "http://localhost:8000/exchange_token"  

app = Flask(__name__)
access_token = None

@app.route('/exchange_token')
def exchange_token():
    global access_token
    code = request.args.get('code')
    
    if code:
        print(f"Received authorization code: {code}")
        
        # Exchange the code for tokens
        response = requests.post(
            'https://www.strava.com/oauth/token',
            data={
                'client_id': CLIENT_ID,
                'client_secret': CLIENT_SECRET,
                'code': code,
                'grant_type': 'authorization_code'
            }
        )
        
        if response.status_code == 200:
            tokens = response.json()
            access_token = tokens['access_token']
            refresh_token = tokens['refresh_token']
            
            print("\n" + "="*50)
            print("SUCCESS! Here are your tokens:")
            print(f"Access Token: {access_token}")
            print(f"Refresh Token: {refresh_token}")
            print("="*50)
            
            # Update the .env file automatically
            update_env_file(access_token, refresh_token)
            
            return """
            <html>
                <body>
                    <h2>Success!</h2>
                    <p>Tokens received and saved to your .env file.</p>
                    <p>You can close this window and restart your backend server.</p>
                </body>
            </html>
            """
        else:
            error_msg = f"Error: {response.status_code} - {response.text}"
            print(error_msg)
            return error_msg
    
    return "No authorization code received"

def update_env_file(access_token, refresh_token):
    """Update the .env file with new tokens"""
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    
    if os.path.exists(env_path):
        with open(env_path, 'r') as f:
            lines = f.readlines()
        
        # Update the tokens in the lines
        updated_lines = []
        for line in lines:
            if line.startswith('STRAVA_ACCESS_TOKEN='):
                updated_lines.append(f'STRAVA_ACCESS_TOKEN={access_token}\n')
            elif line.startswith('STRAVA_REFRESH_TOKEN='):
                updated_lines.append(f'STRAVA_REFRESH_TOKEN={refresh_token}\n')
            else:
                updated_lines.append(line)
        
        # Write back to the file
        with open(env_path, 'w') as f:
            f.writelines(updated_lines)
        
        print("✅ .env file updated automatically!")
    else:
        print("⚠️  .env file not found. Please update manually.")

def run_flask():
    try:
        app.run(port=8000, debug=False)  
    except OSError as e:
        if "Address already in use" in str(e):
            print("\n❌ Port 8000 is already in use. Trying port 5002...")
            try:
                app.run(port=5002, debug=False)
            except OSError:
                print("❌ Both ports 8000 and 5002 are busy.")
                print("💡 Please stop any other servers running on these ports.")
                sys.exit(1)
        else:
            raise e

if __name__ == '__main__':
    # Check if client ID and secret are set
    if not CLIENT_ID or CLIENT_ID == 'your_client_id':
        print("❌ Error: STRAVA_CLIENT_ID not set or still using placeholder")
        print("Please update your .env file with your actual Client ID from Strava")
        exit(1)
    
    if not CLIENT_SECRET or CLIENT_SECRET == 'your_client_secret':
        print("❌ Error: STRAVA_CLIENT_SECRET not set or still using placeholder")
        print("Please update your .env file with your actual Client Secret from Strava")
        exit(1)
    
    print(f"Using Client ID: {CLIENT_ID}")
    print("Starting OAuth flow...")
    
    # Start Flask server in a separate thread
    thread = threading.Thread(target=run_flask)
    thread.daemon = True
    thread.start()
    
    # Give the server a moment to start
    time.sleep(3)
    
    # Open the authorization URL in the browser
    auth_url = f"http://www.strava.com/oauth/authorize?client_id={CLIENT_ID}&response_type=code&redirect_uri={REDIRECT_URI}&approval_prompt=force&scope=activity:read_all"
    
    print("\n🌐 Opening Strava authorization in your browser...")
    print(f"🔗 If it doesn't open automatically, go to: {auth_url}")
    webbrowser.open(auth_url)
    
    print("\n⏳ Waiting for authorization...")
    print("After authorizing, Strava will redirect you back to this app.")
    
    # Keep the script running
    try:
        while access_token is None:
            time.sleep(1)
        print("\n✅ Token retrieval complete! You can now restart your main backend.")
    except KeyboardInterrupt:
        print("\n❌ Script interrupted by user.")
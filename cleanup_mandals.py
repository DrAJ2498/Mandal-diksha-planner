from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import os.path

# --- CONFIGURATION ---
# We specifically target the old title format to avoid deleting your new daily work.
TARGET_PHRASE = "(Chitra Nakshatra)" 

def get_calendar_service():
    SCOPES = ['https://www.googleapis.com/auth/calendar']
    creds = None
    if os.path.exists('token.json'):
        creds = Credentials.from_authorized_user_file('token.json', SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            if not os.path.exists('credentials.json'):
                print("ERROR: credentials.json missing.")
                return None
            flow = InstalledAppFlow.from_client_secrets_file('credentials.json', SCOPES)
            creds = flow.run_local_server(port=0)
        with open('token.json', 'w') as token:
            token.write(creds.to_json())
    return build('calendar', 'v3', credentials=creds)

def main():
    service = get_calendar_service()
    if not service: return

    print(f"Searching for events containing: '{TARGET_PHRASE}'...")
    
    # Search for events in the timeframe of your Sadhana
    events_result = service.events().list(
        calendarId='primary',
        q=TARGET_PHRASE,  # This filter is the magic key
        timeMin='2026-01-01T00:00:00Z',
        singleEvents=True,
        orderBy='startTime'
    ).execute()
    
    events = events_result.get('items', [])

    if not events:
        print("No old events found! You are already clean.")
        return

    print(f"Found {len(events)} events to delete.")
    for event in events:
        print(f"- {event['summary']} ({event['start'].get('date')})")

    confirm = input("\nDelete these events? (y/n): ")
    if confirm.lower() == 'y':
        print("Deleting...")
        for event in events:
            try:
                service.events().delete(calendarId='primary', eventId=event['id']).execute()
                print(f"Deleted: {event['summary']}")
            except Exception as e:
                print(f"Could not delete {event['summary']}: {e}")
        print("Cleanup Complete!")
    else:
        print("Operation cancelled.")

if __name__ == '__main__':
    main()
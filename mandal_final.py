import datetime
import pytz
import time
from skyfield.api import load, wgs84
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import os.path

# --- CONFIGURATION ---
CITY_LAT = 45.5017  # Montreal
CITY_LON = -73.5673 
TIMEZONE_STR = 'America/Toronto'
NUM_MANDALS = 12
TOTAL_CHAPTERS = 53 # Shripad Shri Vallabh Charitramrut

# --- COLOR MAPPING (Vedic Weekday Colors) ---
# Google Calendar Color IDs:
# 1:Lavender, 2:Sage, 3:Grape, 4:Flamingo, 5:Banana, 6:Tangerine, 8:Graphite, 10:Basil, 11:Tomato
COLOR_MAP = {
    0: '1',  # Monday (Moon) -> Lavender (closest to White)
    1: '11', # Tuesday (Mars) -> Tomato (Red)
    2: '10', # Wednesday (Mercury) -> Basil (Green)
    3: '5',  # Thursday (Jupiter) -> Banana (Yellow)
    4: '4',  # Friday (Venus) -> Flamingo (Pink)
    5: '8',  # Saturday (Saturn) -> Graphite (Grey/Black)
    6: '6',  # Sunday (Sun) -> Tangerine (Orange)
}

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

def get_phase_angle(t, montreal, moon, spica):
    observer = montreal.at(t)
    _, moon_lon, _ = observer.observe(moon).apparent().ecliptic_latlon()
    _, spica_lon, _ = observer.observe(spica).apparent().ecliptic_latlon()
    diff = (moon_lon.degrees - spica_lon.degrees) % 360
    target_offset = -6.6666
    return (diff - target_offset + 180) % 360 - 180

def find_chitra_dates_manual():
    print("Loading astronomical data...")
    ts = load.timescale()
    eph = load('de421.bsp')
    earth, moon = eph['earth'], eph['moon']
    montreal = earth + wgs84.latlon(CITY_LAT, CITY_LON)
    from skyfield.api import Star
    spica = Star(ra_hours=(13, 25, 11.58), dec_degrees=(-11, 9, 40.8))
    
    found_dates = []
    current_dt = datetime.datetime(2026, 1, 1, tzinfo=datetime.timezone.utc)
    end_dt = current_dt + datetime.timedelta(days=450)
    
    print("Scanning dates (Safe Mode)...")
    step_hours = 6
    t_curr = ts.from_datetime(current_dt)
    val_curr = get_phase_angle(t_curr, montreal, moon, spica)
    
    while current_dt < end_dt:
        next_dt = current_dt + datetime.timedelta(hours=step_hours)
        t_next = ts.from_datetime(next_dt)
        val_next = get_phase_angle(t_next, montreal, moon, spica)
        
        if val_curr < 0 and val_next >= 0 and (val_next - val_curr) < 180:
            fraction = (0 - val_curr) / (val_next - val_curr)
            seconds_offset = fraction * (step_hours * 3600)
            exact_time = current_dt + datetime.timedelta(seconds=seconds_offset)
            found_dates.append(ts.from_datetime(exact_time))
            
        current_dt = next_dt
        val_curr = val_next
        t_curr = t_next
    return found_dates

def get_daily_chapters(day_index, duration):
    # Mathematically distribute 53 chapters over 'duration' days
    start_ch = int((day_index * TOTAL_CHAPTERS) / duration) + 1
    end_ch = int(((day_index + 1) * TOTAL_CHAPTERS) / duration)
    
    if start_ch == end_ch:
        return f"Ch {start_ch}"
    return f"Ch {start_ch} - {end_ch}"

def main():
    try:
        chitra_starts = find_chitra_dates_manual()
    except Exception as e:
        print(f"Calculation Error: {e}")
        return

    # Filter for Jan 2026 start
    tz = pytz.timezone(TIMEZONE_STR)
    dates = [t.astimezone(tz) for t in chitra_starts]
    start_index = 0
    for i, d in enumerate(dates):
        if d.year == 2026 and d.month == 1:
            start_index = i
            break
            
    # Prepare List
    mandals = []
    for i in range(NUM_MANDALS):
        if start_index + i + 1 >= len(dates): break
        current_start = dates[start_index + i]
        next_start = dates[start_index + i + 1]
        duration = (next_start - current_start).days
        mandals.append({'num': i+1, 'start': current_start, 'duration': duration})

    # Summary
    print(f"\n--- PLAN: {NUM_MANDALS} MANDALS (Daily Breakdown) ---")
    print(f"Total Events to Create: ~{sum(m['duration'] for m in mandals)}")
    
    service = get_calendar_service()
    if not service: return
    
    confirm = input("\nThis will create daily events for the whole year. Proceed? (y/n): ")
    if confirm.lower() != 'y': return
    
    print("Uploading events (this will take about 1-2 minutes)...")
    
    for m in mandals:
        print(f"Processing Mandal {m['num']} ({m['duration']} days)...")
        mandal_start_date = m['start'].date()
        
        for day_i in range(m['duration']):
            # Calculate Date
            event_date = mandal_start_date + datetime.timedelta(days=day_i)
            weekday = event_date.weekday() # 0=Mon, 6=Sun
            
            # Calculate Chapters
            chapters = get_daily_chapters(day_i, m['duration'])
            
            # Create Event
            event_body = {
                'summary': f'Mandal {m["num"]} Day {day_i+1}: Read {chapters}',
                'description': f'Shripad Shri Vallabh Charitramrut Parayan.\nDay {day_i+1} of {m["duration"]}.\nGoal: {chapters}',
                'start': {'date': event_date.isoformat()},
                'end': {'date': (event_date + datetime.timedelta(days=1)).isoformat()},
                'colorId': COLOR_MAP[weekday],
                'transparency': 'transparent', # Shows as "Free"
                'reminders': {'useDefault': False, 'overrides': [{'method': 'popup', 'minutes': 480}]} # 8 AM
            }
            
            try:
                service.events().insert(calendarId='primary', body=event_body).execute()
                # Sleep briefly to be kind to the Google API
                time.sleep(0.15)
            except Exception as e:
                print(f"Error on {event_date}: {e}")

    print("\nSuccess! Your year of Sadhana is colorful and scheduled. Om Sai Ram.")

if __name__ == '__main__':
    main()
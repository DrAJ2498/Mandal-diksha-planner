# Mandal Diksha Sadhana Planner 🌙

An astronomical automation tool that calculates precise **Mandal Diksha** cycles based on the Moon's entry into **Chitra Nakshatra** and syncs a daily reading schedule (Parayan) to Google Calendar.

## 🚀 Features
* **Sidereal Astronomy:** Uses NASA's JPL ephemeris (via `skyfield`) to calculate the exact moment the Moon enters Chitra Nakshatra (Spica - 6°40') in specific coordinates (e.g., Montreal).
* **Dynamic Durations:** Automatically adjusts cycle length (27 vs 28 days) based on real-time moon speeds.
* **Smart Scheduling:** Generates daily "All Day" events with specific chapter reading goals for *Shripad Shri Vallabh Charitramrut*.
* **Vedic Color Coding:** Assigns specific Google Calendar colors to events based on the day of the week (e.g., Orange for Sunday/Sun, Yellow for Thursday/Jupiter).

## 🛠️ Tech Stack
* **Python 3.12**
* **Skyfield:** For high-precision astronomical calculations.
* **Google Calendar API:** For event management.
* **OAuth 2.0:** For secure user authentication.

## 📦 Installation

1.  Clone the repo:
    ```bash
    git clone [https://github.com/YOUR_USERNAME/mandal-planner.git](https://github.com/YOUR_USERNAME/mandal-planner.git)
    ```
2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```
3.  **Setup Credentials:**
    * Enable the Google Calendar API in Google Cloud Console.
    * Download your OAuth 2.0 Client ID JSON and rename it to `credentials.json`.
    * Place it in the root folder.

## 🏃 Usage
Run the script to calculate dates and upload to your calendar:
```bash
python mandal_final.py
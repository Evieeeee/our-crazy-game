"""
Calendar Entry Detection Module
Monitors calendar for new entries and extracts attendee information
"""
import os
import pickle
from datetime import datetime, timedelta
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
import re

import config
from database import SessionLocal, CalendarEntry, log_workflow

# Google Calendar API scopes
SCOPES = ['https://www.googleapis.com/auth/calendar.readonly']


class CalendarDetector:
    """Detects new calendar entries and extracts attendee information"""

    def __init__(self):
        self.service = None
        self.last_check = datetime.utcnow() - timedelta(hours=24)
        self.db = SessionLocal()

    def authenticate_google_calendar(self):
        """Authenticate with Google Calendar API"""
        creds = None

        # Token file stores the user's access and refresh tokens
        token_path = 'token.pickle'

        if os.path.exists(token_path):
            with open(token_path, 'rb') as token:
                creds = pickle.load(token)

        # If there are no valid credentials, let the user log in
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            else:
                if not os.path.exists(config.GOOGLE_CALENDAR_CREDENTIALS):
                    log_workflow('ERROR', 'CalendarDetector',
                                'Google Calendar credentials file not found')
                    raise FileNotFoundError(
                        f"Please download your Google Calendar API credentials "
                        f"and save as '{config.GOOGLE_CALENDAR_CREDENTIALS}'"
                    )

                flow = InstalledAppFlow.from_client_secrets_file(
                    config.GOOGLE_CALENDAR_CREDENTIALS, SCOPES)
                creds = flow.run_local_server(port=0)

            # Save credentials for next run
            with open(token_path, 'wb') as token:
                pickle.dump(creds, token)

        self.service = build('calendar', 'v3', credentials=creds)
        log_workflow('INFO', 'CalendarDetector', 'Successfully authenticated with Google Calendar')

    def extract_email_from_text(self, text):
        """Extract email address from text"""
        if not text:
            return None

        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, text)
        return matches[0] if matches else None

    def get_new_calendar_entries(self):
        """Fetch new calendar entries since last check"""
        if not self.service:
            self.authenticate_google_calendar()

        try:
            # Get events from last check until now
            now = datetime.utcnow().isoformat() + 'Z'
            last_check_iso = self.last_check.isoformat() + 'Z'

            events_result = self.service.events().list(
                calendarId='primary',
                timeMin=last_check_iso,
                maxResults=100,
                singleEvents=True,
                orderBy='startTime'
            ).execute()

            events = events_result.get('items', [])

            new_entries = []
            for event in events:
                # Check if already processed
                existing = self.db.query(CalendarEntry).filter_by(
                    calendar_event_id=event['id']
                ).first()

                if existing:
                    continue

                # Extract attendee information
                attendees = event.get('attendees', [])
                description = event.get('description', '')

                for attendee in attendees:
                    attendee_email = attendee.get('email')
                    attendee_name = attendee.get('displayName', '')

                    # Skip if it's the organizer or no email
                    if not attendee_email or attendee.get('organizer', False):
                        continue

                    # Create calendar entry
                    entry = CalendarEntry(
                        calendar_event_id=event['id'],
                        title=event.get('summary', ''),
                        description=description,
                        attendee_email=attendee_email,
                        attendee_name=attendee_name,
                        event_datetime=datetime.fromisoformat(
                            event['start'].get('dateTime', event['start'].get('date'))
                            .replace('Z', '+00:00')
                        ),
                        location=event.get('location', '')
                    )

                    self.db.add(entry)
                    new_entries.append(entry)

                # Also check description for email addresses
                if description:
                    email = self.extract_email_from_text(description)
                    if email:
                        # Check if we already have this email from attendees
                        email_exists = any(e.attendee_email == email for e in new_entries
                                         if e.calendar_event_id == event['id'])

                        if not email_exists:
                            entry = CalendarEntry(
                                calendar_event_id=event['id'] + '_desc',
                                title=event.get('summary', ''),
                                description=description,
                                attendee_email=email,
                                attendee_name='',
                                event_datetime=datetime.fromisoformat(
                                    event['start'].get('dateTime', event['start'].get('date'))
                                    .replace('Z', '+00:00')
                                ),
                                location=event.get('location', '')
                            )
                            self.db.add(entry)
                            new_entries.append(entry)

            self.db.commit()
            self.last_check = datetime.utcnow()

            log_workflow('INFO', 'CalendarDetector',
                        f'Found {len(new_entries)} new calendar entries',
                        {'count': len(new_entries)})

            return new_entries

        except HttpError as error:
            log_workflow('ERROR', 'CalendarDetector', f'Calendar API error: {error}')
            return []

    def get_unprocessed_entries(self):
        """Get calendar entries that haven't been processed yet"""
        return self.db.query(CalendarEntry).filter_by(processed=False).all()

    def mark_as_processed(self, entry_id):
        """Mark a calendar entry as processed"""
        entry = self.db.query(CalendarEntry).filter_by(id=entry_id).first()
        if entry:
            entry.processed = True
            self.db.commit()

    def close(self):
        """Close database connection"""
        self.db.close()

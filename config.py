"""
Configuration file for the Calendar Entry Agentic Workflow
"""
import os
from dotenv import load_dotenv

load_dotenv()

# Calendar Configuration
CALENDAR_TYPE = os.getenv('CALENDAR_TYPE', 'google')  # 'google' or 'outlook'
GOOGLE_CALENDAR_CREDENTIALS = os.getenv('GOOGLE_CALENDAR_CREDENTIALS', 'credentials.json')
CALENDAR_CHECK_INTERVAL = int(os.getenv('CALENDAR_CHECK_INTERVAL', 300))  # seconds

# AI Configuration
ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY', '')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
AI_PROVIDER = os.getenv('AI_PROVIDER', 'anthropic')  # 'anthropic' or 'openai'

# Social Media API Keys
TWITTER_API_KEY = os.getenv('TWITTER_API_KEY', '')
TWITTER_API_SECRET = os.getenv('TWITTER_API_SECRET', '')
TWITTER_ACCESS_TOKEN = os.getenv('TWITTER_ACCESS_TOKEN', '')
TWITTER_ACCESS_SECRET = os.getenv('TWITTER_ACCESS_SECRET', '')

LINKEDIN_ACCESS_TOKEN = os.getenv('LINKEDIN_ACCESS_TOKEN', '')

# Email Configuration
SMTP_SERVER = os.getenv('SMTP_SERVER', 'smtp.gmail.com')
SMTP_PORT = int(os.getenv('SMTP_PORT', 587))
EMAIL_ADDRESS = os.getenv('EMAIL_ADDRESS', '')
EMAIL_PASSWORD = os.getenv('EMAIL_PASSWORD', '')

# Web Scraping Configuration
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'

# Monitoring Configuration
EVENT_CHECK_INTERVAL = int(os.getenv('EVENT_CHECK_INTERVAL', 3600))  # seconds
MAX_EVENTS_PER_CHECK = int(os.getenv('MAX_EVENTS_PER_CHECK', 10))

# Database Configuration
DATABASE_PATH = os.getenv('DATABASE_PATH', 'workflow_data.db')

# Logging Configuration
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')
LOG_FILE = os.getenv('LOG_FILE', 'workflow.log')

# Company Information
COMPANY_NAME = os.getenv('COMPANY_NAME', 'Content Clicks')
COMPANY_WEBSITE = os.getenv('COMPANY_WEBSITE', 'https://contentclicks.com')

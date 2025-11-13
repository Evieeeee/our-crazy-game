# Calendar Entry Agentic Workflow

An intelligent automation system that detects calendar entries, discovers contact information, monitors online activity, and sends personalized outreach messages.

## 🎯 What It Does

This agentic workflow automates relationship-building by:

1. **Detecting Calendar Entries** - Monitors your Google Calendar for new meetings
2. **Extracting Contact Info** - Identifies attendee email addresses and names
3. **Discovering Online Presence** - Finds websites and social media accounts
4. **Monitoring for Events** - Watches for blog posts, social media updates, product launches, and reels
5. **Generating Personalized Responses** - Uses AI to create genuine, contextual messages
6. **Sending Outreach** - Delivers messages via email, blog comments, or social media

## 🏗️ Architecture

```
┌─────────────────────┐
│  Google Calendar    │
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Calendar Detector   │ ──→ Detects new entries
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Contact Finder     │ ──→ Discovers websites & social profiles
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Event Monitor      │ ──→ Tracks blogs, tweets, posts, reels
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│ Response Generator  │ ──→ AI-powered personalized messages
└──────────┬──────────┘
           │
           ▼
┌─────────────────────┐
│  Outreach Sender    │ ──→ Sends via email/social media
└─────────────────────┘
```

## 📋 Prerequisites

- Python 3.8 or higher
- Google Calendar API credentials
- AI API key (Anthropic Claude or OpenAI GPT-4)
- Email account for sending (Gmail recommended)
- Optional: Twitter API credentials, LinkedIn API access

## 🚀 Installation

### 1. Clone and Setup

```bash
cd our-crazy-game
pip install -r requirements.txt
```

### 2. Configure Environment

Copy the example environment file:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# AI Configuration (required)
ANTHROPIC_API_KEY=your_anthropic_api_key_here
# OR
OPENAI_API_KEY=your_openai_api_key_here
AI_PROVIDER=anthropic  # or 'openai'

# Email Configuration (required)
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_app_password

# Company Information
COMPANY_NAME=Content Clicks
COMPANY_WEBSITE=https://contentclicks.com
```

### 3. Setup Google Calendar API

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project
3. Enable Google Calendar API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download credentials as `credentials.json` in the project directory

### 4. (Optional) Setup Social Media APIs

**Twitter:**
1. Apply for Twitter Developer Account
2. Create an app
3. Add API keys to `.env`

**LinkedIn:**
1. Create LinkedIn App
2. Get access token
3. Add to `.env`

## 🎮 Usage

### Run Once (Test Mode)

Run the workflow a single time:

```bash
python main.py --mode once
```

### Run Continuously

Run the workflow on a schedule:

```bash
python main.py --mode continuous
```

This will:
- Check calendar every 5 minutes (configurable)
- Monitor for events every hour (configurable)
- Generate and send responses automatically

### Configuration Options

Edit `config.py` or set environment variables:

```python
CALENDAR_CHECK_INTERVAL = 300  # seconds (5 minutes)
EVENT_CHECK_INTERVAL = 3600    # seconds (1 hour)
MAX_EVENTS_PER_CHECK = 10      # max events to process per cycle
```

## 📊 Database

The system uses SQLite to track:
- Calendar entries
- Contacts and their social profiles
- Monitored events (blog posts, tweets, etc.)
- Outreach messages sent
- Workflow logs

Database file: `workflow_data.db`

## 🔍 How It Works

### 1. Calendar Detection

Monitors Google Calendar for new events with attendees:

```python
# Automatically detects:
- Meeting title
- Attendee emails and names
- Meeting date/time
- Description (for additional context)
```

### 2. Contact Discovery

For each attendee email:

```python
# Finds:
- Company website
- LinkedIn profile
- Twitter handle
- Instagram handle
- Facebook page
```

### 3. Event Monitoring

Monitors multiple channels:

**Websites:**
- RSS feeds
- Blog pages
- Product announcements

**Twitter:**
- Recent tweets
- Threads
- Media posts

**LinkedIn:**
- Posts and updates
- Articles

**Instagram:**
- Posts
- Reels
- Stories

### 4. Response Generation

Uses AI (Claude/GPT-4) to generate contextual responses:

```python
# For blog posts:
"Hey [Name], I just read your blog about [topic].
Really insightful point about [specific detail].
Looking forward to our meeting on [date] to discuss this further!"

# For tweets:
"Great point about [topic]! Can't wait to chat more
about this when we meet."

# For product launches:
"Congratulations on launching [product]! The [feature]
looks particularly impressive. Excited to learn more in our upcoming call."
```

### 5. Outreach Delivery

Sends messages via the most appropriate channel:

- **Blog posts** → Blog comment (when possible) or email
- **Tweets** → Twitter reply
- **LinkedIn posts** → LinkedIn comment
- **Instagram** → Instagram comment
- **Default** → Email

## 🎨 Customization

### Modify AI Prompts

Edit `response_generator.py` to customize message tone and style:

```python
def _generate_blog_response(self, context):
    prompt = f"""Your custom prompt here..."""
    # Customize for your brand voice
```

### Add New Event Types

Extend `event_monitor.py`:

```python
def _monitor_youtube(self, contact):
    """Monitor YouTube for new videos"""
    # Your implementation
```

### Custom Outreach Channels

Extend `outreach_sender.py`:

```python
def _send_slack_message(self, contact, message):
    """Send via Slack"""
    # Your implementation
```

## 🛡️ Safety Features

- **Rate Limiting**: Delays between messages to avoid spam
- **Duplicate Prevention**: Tracks sent messages to avoid repeats
- **Manual Review**: Set to log-only mode for review before sending
- **Error Handling**: Comprehensive error logging and recovery

### Enable Review Mode

Before sending, review generated messages:

```python
# In outreach_sender.py, set to log-only:
def _post_blog_comment(self, blog_url, comment):
    # Just log instead of posting
    log_workflow('INFO', 'OutreachSender', f'Would post: {comment}')
    return True
```

## 📈 Monitoring

### View Logs

```bash
# Real-time logs
tail -f workflow.log

# Check database
sqlite3 workflow_data.db
SELECT * FROM workflow_logs ORDER BY timestamp DESC LIMIT 10;
```

### Statistics

```python
# Check sent messages
SELECT message_type, COUNT(*) FROM outreach_messages
GROUP BY message_type;

# Recent events detected
SELECT event_type, COUNT(*) FROM monitored_events
WHERE detected_at > datetime('now', '-7 days')
GROUP BY event_type;
```

## 🔧 Troubleshooting

### Calendar Not Detecting Entries

1. Check Google Calendar credentials
2. Ensure OAuth consent screen is configured
3. Verify calendar permissions in token.pickle

### AI Responses Not Generated

1. Verify API keys in `.env`
2. Check API quota/limits
3. Review logs for errors

### Messages Not Sending

1. For email: Check SMTP settings and app password
2. For Twitter: Verify API credentials and permissions
3. For blog comments: May need platform-specific implementation

### Rate Limiting Issues

Increase delays in `outreach_sender.py`:

```python
time.sleep(5)  # Increase from 2 to 5 seconds
```

## 🤝 Contributing

This is a framework you can extend:

1. Add new social media platforms
2. Implement platform-specific comment systems
3. Add webhook support for real-time calendar updates
4. Create a dashboard UI
5. Add analytics and reporting

## 📄 License

MIT License - feel free to use and modify for your needs

## ⚠️ Important Notes

### Compliance

- **CAN-SPAM Act**: Ensure all emails have unsubscribe options
- **GDPR**: Handle personal data appropriately
- **Platform Terms**: Respect API terms of service for each platform
- **Rate Limits**: Don't overwhelm servers or violate rate limits

### Best Practices

1. **Review First**: Run in review mode before enabling automated sending
2. **Start Small**: Test with a few contacts before scaling
3. **Monitor Quality**: Regularly review generated messages
4. **Respect Privacy**: Only use publicly available information
5. **Be Genuine**: The AI generates genuine responses - keep it that way

## 🎯 Use Cases

- **Sales Teams**: Warm up leads before meetings
- **Content Creators**: Engage with collaborators
- **Agencies**: Maintain client relationships
- **Networking**: Stay connected with professional contacts
- **Partnerships**: Build stronger business relationships

## 📞 Support

For issues or questions:
1. Check logs: `workflow.log`
2. Review database: `workflow_data.db`
3. Enable debug logging: `LOG_LEVEL=DEBUG` in `.env`

## 🚦 Getting Started Checklist

- [ ] Install Python dependencies
- [ ] Configure `.env` file
- [ ] Setup Google Calendar API credentials
- [ ] Add AI API key (Anthropic or OpenAI)
- [ ] Configure email settings
- [ ] Run test: `python main.py --mode once`
- [ ] Review generated messages
- [ ] Enable continuous mode when ready

---

**Built for Content Clicks** - Automating meaningful connections, one calendar entry at a time.

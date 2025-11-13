# Quick Start Guide

Get up and running in 5 minutes!

## Step 1: Install Dependencies

```bash
./setup.sh
```

Or manually:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

## Step 2: Configure Credentials

### Required: AI API Key

Choose one:

**Option A: Anthropic Claude (Recommended)**
```bash
# Get API key from: https://console.anthropic.com/
# Add to .env:
ANTHROPIC_API_KEY=sk-ant-xxxxx
AI_PROVIDER=anthropic
```

**Option B: OpenAI GPT-4**
```bash
# Get API key from: https://platform.openai.com/
# Add to .env:
OPENAI_API_KEY=sk-xxxxx
AI_PROVIDER=openai
```

### Required: Email Configuration

For Gmail:

1. Enable 2-Factor Authentication
2. Generate App Password: https://myaccount.google.com/apppasswords
3. Add to `.env`:

```bash
EMAIL_ADDRESS=your-email@gmail.com
EMAIL_PASSWORD=your-app-password
```

### Required: Google Calendar

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create new project
3. Enable Google Calendar API
4. Create OAuth 2.0 credentials (Desktop app)
5. Download as `credentials.json`
6. Place in project directory

## Step 3: Test Run

```bash
source venv/bin/activate
python main.py --mode once
```

On first run, you'll be prompted to authorize Google Calendar access.

## Step 4: Monitor Output

Watch the logs:

```bash
tail -f workflow.log
```

Check what was detected:

```bash
sqlite3 workflow_data.db
SELECT * FROM calendar_entries;
SELECT * FROM contacts;
SELECT * FROM monitored_events;
```

## Step 5: Review Messages

Before enabling automated sending, review generated messages in logs:

```
[2024-01-15 10:30:45] INFO - ResponseGenerator - Generated response for contact@example.com
```

## Step 6: Enable Continuous Mode

Once you're happy with the results:

```bash
python main.py --mode continuous
```

This runs in the background and processes:
- New calendar entries every 5 minutes
- Event monitoring every hour
- Automatic response generation and sending

## Optional: Social Media Integration

### Twitter

1. Apply for Developer Account: https://developer.twitter.com/
2. Create App
3. Get API keys
4. Add to `.env`:

```bash
TWITTER_API_KEY=xxxxx
TWITTER_API_SECRET=xxxxx
TWITTER_ACCESS_TOKEN=xxxxx
TWITTER_ACCESS_SECRET=xxxxx
```

### LinkedIn

1. Create LinkedIn App: https://www.linkedin.com/developers/
2. Get access token
3. Add to `.env`:

```bash
LINKEDIN_ACCESS_TOKEN=xxxxx
```

## Troubleshooting

### "No module named 'google'"

```bash
pip install --upgrade google-auth google-auth-oauthlib google-api-python-client
```

### "Calendar API error"

- Check `credentials.json` exists
- Delete `token.pickle` and re-authenticate
- Verify Google Calendar API is enabled

### "AI API error"

- Check API key in `.env`
- Verify API key has credits/quota
- Check LOG_LEVEL=DEBUG for details

### "Email sending failed"

- Use App Password, not regular password
- Check SMTP settings for your provider
- Test with a simple email client first

## What to Expect

### First Run

```
Detecting new calendar entries...
Found 2 new calendar entries
  ✓ Contact info found for: john@example.com
  ✓ Contact info found for: sarah@company.com

Monitoring contacts for events...
Found 3 new blog posts
Found 5 new tweets

Generating responses...
Generated 8 personalized messages

Sending messages...
Sent 8 messages successfully
```

### Database Growth

- **Calendar Entries**: One per meeting attendee
- **Contacts**: One per unique email
- **Events**: Multiple per contact (blogs, tweets, etc.)
- **Messages**: One per outreach sent

## Best Practices

1. **Start Small**: Test with one or two contacts first
2. **Review First**: Check generated messages before sending
3. **Monitor Logs**: Watch for errors or issues
4. **Respect Limits**: Don't overwhelm contacts with messages
5. **Be Genuine**: Let AI create authentic, helpful responses

## Safety Mode

To review messages without sending:

In `outreach_sender.py`, comment out actual sending and just log:

```python
def _send_email(self, to_email, subject, message, reference_url=None):
    logger.info(f"Would send email to {to_email}")
    logger.info(f"Subject: {subject}")
    logger.info(f"Message: {message}")
    return True  # Pretend it worked
```

## Next Steps

- Customize AI prompts in `response_generator.py`
- Add more social platforms in `event_monitor.py`
- Create a dashboard to view activity
- Set up webhooks for real-time calendar updates
- Add Slack notifications for sent messages

## Support

Check the full README.md for detailed documentation.

---

**Happy Automating!** 🚀

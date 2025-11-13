"""
Outreach Sender Module
Sends messages via email, social media, or blog comments
"""
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import tweepy
import requests
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
import time

import config
from database import SessionLocal, OutreachMessage, log_workflow


class OutreachSender:
    """Sends outreach messages via various channels"""

    def __init__(self):
        self.db = SessionLocal()
        self.twitter_client = None
        self._setup_twitter()

    def _setup_twitter(self):
        """Setup Twitter API client"""
        if all([config.TWITTER_API_KEY, config.TWITTER_API_SECRET,
                config.TWITTER_ACCESS_TOKEN, config.TWITTER_ACCESS_SECRET]):
            try:
                auth = tweepy.OAuthHandler(
                    config.TWITTER_API_KEY,
                    config.TWITTER_API_SECRET
                )
                auth.set_access_token(
                    config.TWITTER_ACCESS_TOKEN,
                    config.TWITTER_ACCESS_SECRET
                )
                self.twitter_client = tweepy.API(auth)
                log_workflow('INFO', 'OutreachSender', 'Twitter API initialized')
            except Exception as e:
                log_workflow('WARNING', 'OutreachSender', f'Twitter API setup failed: {e}')

    def send_message(self, response_data):
        """
        Send message via appropriate channel

        Args:
            response_data: dict containing:
                - contact: Contact object
                - event: MonitoredEvent object
                - message: Generated message text
                - subject: Email subject (if applicable)
                - platform: Platform to send on

        Returns:
            bool: Success status
        """
        contact = response_data['contact']
        event = response_data['event']
        message = response_data['message']
        platform = response_data.get('platform', 'email')

        try:
            # Determine best channel
            if platform == 'website' and event.event_type == 'blog_post':
                # Post comment on blog
                success = self._post_blog_comment(event.url, message)
                message_type = 'blog_comment'

            elif platform == 'twitter':
                # Reply on Twitter
                success = self._send_twitter_reply(event.url, message)
                message_type = 'twitter'

            elif platform == 'linkedin':
                # LinkedIn comment (placeholder)
                success = self._send_linkedin_message(contact, message)
                message_type = 'linkedin'

            elif platform == 'instagram':
                # Instagram comment (placeholder)
                success = self._send_instagram_comment(event.url, message)
                message_type = 'instagram'

            else:
                # Default to email
                success = self._send_email(
                    contact.email,
                    response_data.get('subject', 'Following up'),
                    message,
                    event.url
                )
                message_type = 'email'

            # Log the outreach
            outreach = OutreachMessage(
                contact_id=contact.id,
                event_id=event.id,
                message_type=message_type,
                message_content=message,
                recipient=contact.email,
                status='sent' if success else 'failed'
            )
            self.db.add(outreach)
            self.db.commit()

            if success:
                log_workflow('INFO', 'OutreachSender',
                           f'Sent {message_type} to {contact.email}')
            else:
                log_workflow('WARNING', 'OutreachSender',
                           f'Failed to send {message_type} to {contact.email}')

            return success

        except Exception as e:
            log_workflow('ERROR', 'OutreachSender', f'Error sending message: {e}')
            return False

    def _send_email(self, to_email, subject, message, reference_url=None):
        """Send email message"""
        try:
            # Create message
            msg = MIMEMultipart('alternative')
            msg['From'] = config.EMAIL_ADDRESS
            msg['To'] = to_email
            msg['Subject'] = subject

            # Create HTML body
            html_body = f"""
            <html>
            <body>
                <p>{message.replace(chr(10), '<br>')}</p>
                {f'<p><small><a href="{reference_url}">View original content</a></small></p>' if reference_url else ''}
                <br>
                <p>Best regards,<br>
                {config.COMPANY_NAME}<br>
                <a href="{config.COMPANY_WEBSITE}">{config.COMPANY_WEBSITE}</a></p>
            </body>
            </html>
            """

            # Create plain text version
            text_body = f"{message}\n\n"
            if reference_url:
                text_body += f"View original: {reference_url}\n\n"
            text_body += f"Best regards,\n{config.COMPANY_NAME}\n{config.COMPANY_WEBSITE}"

            msg.attach(MIMEText(text_body, 'plain'))
            msg.attach(MIMEText(html_body, 'html'))

            # Send email
            with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
                server.starttls()
                server.login(config.EMAIL_ADDRESS, config.EMAIL_PASSWORD)
                server.send_message(msg)

            return True

        except Exception as e:
            log_workflow('ERROR', 'OutreachSender', f'Error sending email: {e}')
            return False

    def _send_twitter_reply(self, tweet_url, message):
        """Reply to a Twitter post"""
        if not self.twitter_client:
            log_workflow('WARNING', 'OutreachSender', 'Twitter client not configured')
            return False

        try:
            # Extract tweet ID from URL
            tweet_id = tweet_url.split('/')[-1]

            # Post reply
            self.twitter_client.update_status(
                status=message,
                in_reply_to_status_id=tweet_id,
                auto_populate_reply_metadata=True
            )

            return True

        except Exception as e:
            log_workflow('ERROR', 'OutreachSender', f'Error posting Twitter reply: {e}')
            return False

    def _post_blog_comment(self, blog_url, comment):
        """
        Post comment on blog (using Selenium for browser automation)
        This is a generic implementation - you'll need to customize for specific blog platforms
        """
        try:
            # Note: This is a placeholder implementation
            # Real implementation would need to:
            # 1. Detect blog platform (WordPress, Medium, etc.)
            # 2. Handle authentication if required
            # 3. Find comment form elements
            # 4. Submit comment

            log_workflow('INFO', 'OutreachSender',
                        f'Blog commenting would post to: {blog_url}')
            log_workflow('INFO', 'OutreachSender',
                        f'Comment: {comment}')

            # For safety, we'll just log instead of actually posting
            # Uncomment and customize the code below for actual posting

            # options = Options()
            # options.add_argument('--headless')
            # options.add_argument('--no-sandbox')
            # options.add_argument('--disable-dev-shm-usage')
            #
            # service = Service(ChromeDriverManager().install())
            # driver = webdriver.Chrome(service=service, options=options)
            #
            # driver.get(blog_url)
            # time.sleep(2)
            #
            # # Find comment box (customize selectors)
            # comment_box = driver.find_element(By.ID, "comment")
            # comment_box.send_keys(comment)
            #
            # # Find and click submit (customize selector)
            # submit_btn = driver.find_element(By.ID, "submit")
            # submit_btn.click()
            #
            # driver.quit()

            return True

        except Exception as e:
            log_workflow('ERROR', 'OutreachSender', f'Error posting blog comment: {e}')
            return False

    def _send_linkedin_message(self, contact, message):
        """Send LinkedIn message (requires LinkedIn API access)"""
        # LinkedIn messaging requires:
        # 1. OAuth authentication
        # 2. LinkedIn Marketing Developer Platform access
        # 3. Proper permissions

        log_workflow('INFO', 'OutreachSender',
                    f'LinkedIn messaging to {contact.linkedin_url}')
        log_workflow('INFO', 'OutreachSender',
                    f'Message: {message}')

        # Placeholder - implement with LinkedIn API
        return False

    def _send_instagram_comment(self, post_url, comment):
        """Comment on Instagram post (requires Instagram Graph API)"""
        # Instagram commenting requires:
        # 1. Instagram Business Account
        # 2. Facebook App
        # 3. Instagram Graph API access

        log_workflow('INFO', 'OutreachSender',
                    f'Instagram commenting on {post_url}')
        log_workflow('INFO', 'OutreachSender',
                    f'Comment: {comment}')

        # Placeholder - implement with Instagram Graph API
        return False

    def send_batch(self, responses):
        """Send multiple messages"""
        results = {
            'success': 0,
            'failed': 0
        }

        for response in responses:
            success = self.send_message(response)
            if success:
                results['success'] += 1
            else:
                results['failed'] += 1

            # Add delay between messages to avoid rate limiting
            time.sleep(2)

        log_workflow('INFO', 'OutreachSender',
                    f"Batch send complete: {results['success']} sent, {results['failed']} failed")

        return results

    def close(self):
        """Close database connection"""
        self.db.close()

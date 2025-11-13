"""
Event Monitoring Module
Monitors websites and social media for new content/events
"""
import requests
from bs4 import BeautifulSoup
import feedparser
from datetime import datetime, timedelta
import tweepy
import re
from newspaper import Article
import json

import config
from database import SessionLocal, Contact, MonitoredEvent, log_workflow


class EventMonitor:
    """Monitors contact's online presence for events (blogs, posts, products, etc.)"""

    def __init__(self):
        self.db = SessionLocal()
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': config.USER_AGENT})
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
                log_workflow('INFO', 'EventMonitor', 'Twitter API initialized')
            except Exception as e:
                log_workflow('WARNING', 'EventMonitor', f'Twitter API setup failed: {e}')

    def monitor_contact(self, contact):
        """Monitor all platforms for a contact"""
        events = []

        # Monitor website for blog posts
        if contact.website:
            blog_events = self._monitor_blog(contact)
            events.extend(blog_events)

        # Monitor Twitter
        if contact.twitter_handle and self.twitter_client:
            twitter_events = self._monitor_twitter(contact)
            events.extend(twitter_events)

        # Monitor LinkedIn
        if contact.linkedin_url:
            linkedin_events = self._monitor_linkedin(contact)
            events.extend(linkedin_events)

        # Monitor Instagram
        if contact.instagram_handle:
            instagram_events = self._monitor_instagram(contact)
            events.extend(instagram_events)

        log_workflow('INFO', 'EventMonitor',
                    f'Monitored contact {contact.email}, found {len(events)} events')

        return events

    def _monitor_blog(self, contact):
        """Monitor website for blog posts and updates"""
        events = []

        try:
            # Try to find RSS feed
            rss_urls = self._find_rss_feeds(contact.website)

            if rss_urls:
                # Parse RSS feeds
                for rss_url in rss_urls:
                    events.extend(self._parse_rss_feed(contact, rss_url))
            else:
                # Fallback: Scrape common blog paths
                events.extend(self._scrape_blog_pages(contact))

        except Exception as e:
            log_workflow('WARNING', 'EventMonitor',
                        f'Error monitoring blog for {contact.email}: {e}')

        return events

    def _find_rss_feeds(self, website):
        """Find RSS feeds on website"""
        rss_urls = []

        try:
            response = self.session.get(website, timeout=10)
            if response.status_code != 200:
                return rss_urls

            soup = BeautifulSoup(response.text, 'html.parser')

            # Look for RSS feed links
            for link in soup.find_all('link', type='application/rss+xml'):
                href = link.get('href')
                if href:
                    if not href.startswith('http'):
                        from urllib.parse import urljoin
                        href = urljoin(website, href)
                    rss_urls.append(href)

            # Also check common RSS paths
            common_paths = ['/feed', '/rss', '/blog/feed', '/feeds/posts/default']
            for path in common_paths:
                from urllib.parse import urljoin
                feed_url = urljoin(website, path)
                try:
                    r = self.session.head(feed_url, timeout=5)
                    if r.status_code == 200:
                        rss_urls.append(feed_url)
                except Exception:
                    pass

        except Exception as e:
            log_workflow('DEBUG', 'EventMonitor', f'Error finding RSS feeds: {e}')

        return list(set(rss_urls))

    def _parse_rss_feed(self, contact, rss_url):
        """Parse RSS feed for recent posts"""
        events = []

        try:
            feed = feedparser.parse(rss_url)

            # Get posts from last 7 days
            cutoff_date = datetime.now() - timedelta(days=7)

            for entry in feed.entries[:config.MAX_EVENTS_PER_CHECK]:
                published = None
                if hasattr(entry, 'published_parsed'):
                    published = datetime(*entry.published_parsed[:6])
                elif hasattr(entry, 'updated_parsed'):
                    published = datetime(*entry.updated_parsed[:6])

                if published and published < cutoff_date:
                    continue

                # Check if event already exists
                existing = self.db.query(MonitoredEvent).filter_by(
                    contact_id=contact.id,
                    url=entry.link
                ).first()

                if existing:
                    continue

                # Extract content
                content = ''
                if hasattr(entry, 'summary'):
                    content = entry.summary
                elif hasattr(entry, 'description'):
                    content = entry.description

                # Clean HTML from content
                soup = BeautifulSoup(content, 'html.parser')
                content = soup.get_text()[:1000]

                event = MonitoredEvent(
                    contact_id=contact.id,
                    event_type='blog_post',
                    platform='website',
                    title=entry.title,
                    content=content,
                    url=entry.link
                )

                self.db.add(event)
                events.append(event)

            self.db.commit()

        except Exception as e:
            log_workflow('WARNING', 'EventMonitor', f'Error parsing RSS feed: {e}')

        return events

    def _scrape_blog_pages(self, contact):
        """Scrape blog pages if no RSS feed found"""
        events = []

        try:
            # Try common blog URLs
            blog_paths = ['/blog', '/news', '/articles', '/posts']

            for path in blog_paths:
                from urllib.parse import urljoin
                blog_url = urljoin(contact.website, path)

                try:
                    response = self.session.get(blog_url, timeout=10)
                    if response.status_code == 200:
                        events.extend(self._extract_articles_from_page(
                            contact, blog_url, response.text))
                        break
                except Exception:
                    continue

        except Exception as e:
            log_workflow('DEBUG', 'EventMonitor', f'Error scraping blog: {e}')

        return events

    def _extract_articles_from_page(self, contact, page_url, html):
        """Extract article links from HTML page"""
        events = []

        try:
            soup = BeautifulSoup(html, 'html.parser')

            # Look for article links
            article_links = soup.find_all('a', href=True)

            for link in article_links[:10]:
                href = link.get('href')
                if not href or href.startswith('#'):
                    continue

                from urllib.parse import urljoin
                full_url = urljoin(page_url, href)

                # Try to extract article content
                try:
                    article = Article(full_url)
                    article.download()
                    article.parse()

                    # Check if already exists
                    existing = self.db.query(MonitoredEvent).filter_by(
                        contact_id=contact.id,
                        url=full_url
                    ).first()

                    if existing:
                        continue

                    event = MonitoredEvent(
                        contact_id=contact.id,
                        event_type='blog_post',
                        platform='website',
                        title=article.title,
                        content=article.text[:1000],
                        url=full_url
                    )

                    self.db.add(event)
                    events.append(event)

                except Exception:
                    continue

            self.db.commit()

        except Exception as e:
            log_workflow('DEBUG', 'EventMonitor', f'Error extracting articles: {e}')

        return events

    def _monitor_twitter(self, contact):
        """Monitor Twitter for recent tweets"""
        events = []

        if not self.twitter_client:
            return events

        try:
            tweets = self.twitter_client.user_timeline(
                screen_name=contact.twitter_handle,
                count=20,
                tweet_mode='extended'
            )

            cutoff_date = datetime.now() - timedelta(days=7)

            for tweet in tweets:
                if tweet.created_at < cutoff_date:
                    continue

                # Check if already exists
                tweet_url = f'https://twitter.com/{contact.twitter_handle}/status/{tweet.id}'
                existing = self.db.query(MonitoredEvent).filter_by(
                    contact_id=contact.id,
                    url=tweet_url
                ).first()

                if existing:
                    continue

                event = MonitoredEvent(
                    contact_id=contact.id,
                    event_type='social_post',
                    platform='twitter',
                    title='Tweet',
                    content=tweet.full_text,
                    url=tweet_url
                )

                self.db.add(event)
                events.append(event)

            self.db.commit()

        except Exception as e:
            log_workflow('WARNING', 'EventMonitor',
                        f'Error monitoring Twitter for {contact.email}: {e}')

        return events

    def _monitor_linkedin(self, contact):
        """Monitor LinkedIn for updates"""
        # LinkedIn API requires OAuth and is more restricted
        # This is a placeholder for LinkedIn integration
        events = []

        log_workflow('DEBUG', 'EventMonitor',
                    'LinkedIn monitoring not yet implemented')

        return events

    def _monitor_instagram(self, contact):
        """Monitor Instagram for new posts/reels"""
        # Instagram Graph API requires OAuth and business accounts
        # This is a placeholder for Instagram integration
        events = []

        log_workflow('DEBUG', 'EventMonitor',
                    'Instagram monitoring not yet implemented')

        return events

    def get_unprocessed_events(self):
        """Get events that haven't been processed yet"""
        return self.db.query(MonitoredEvent).filter_by(processed=False).all()

    def mark_as_processed(self, event_id):
        """Mark an event as processed"""
        event = self.db.query(MonitoredEvent).filter_by(id=event_id).first()
        if event:
            event.processed = True
            self.db.commit()

    def close(self):
        """Close database connection"""
        self.db.close()

"""
Contact Finder Module
Discovers website and social media accounts from email addresses
"""
import re
import requests
from bs4 import BeautifulSoup
import time
from urllib.parse import urlparse, urljoin
import json

import config
from database import SessionLocal, Contact, log_workflow


class ContactFinder:
    """Finds contact information including website and social media accounts"""

    def __init__(self):
        self.db = SessionLocal()
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': config.USER_AGENT})

    def find_contact_info(self, email, name=None):
        """
        Find comprehensive contact information from email
        Returns Contact object or None
        """
        # Check if contact already exists
        existing = self.db.query(Contact).filter_by(email=email).first()
        if existing:
            log_workflow('INFO', 'ContactFinder', f'Contact already exists: {email}')
            return existing

        log_workflow('INFO', 'ContactFinder', f'Finding contact info for: {email}')

        # Extract domain from email
        domain = email.split('@')[1] if '@' in email else None

        contact_info = {
            'email': email,
            'name': name or '',
            'company': '',
            'website': '',
            'linkedin_url': '',
            'twitter_handle': '',
            'facebook_url': '',
            'instagram_handle': '',
            'other_social': {}
        }

        # Try to get website from domain
        if domain:
            website = self._find_website_from_domain(domain)
            if website:
                contact_info['website'] = website
                # Extract additional info from website
                self._extract_info_from_website(website, contact_info)

        # Search for social media profiles
        if name:
            self._find_social_media_profiles(name, email, contact_info)

        # Use search engines to find more info
        self._search_for_contact_info(email, name, contact_info)

        # Create and save contact
        contact = Contact(**contact_info)
        self.db.add(contact)
        self.db.commit()

        log_workflow('INFO', 'ContactFinder', f'Contact info found for: {email}',
                    {'website': contact_info['website'],
                     'social_profiles': len([v for v in contact_info.values() if v])})

        return contact

    def _find_website_from_domain(self, domain):
        """Try to find website from email domain"""
        possible_urls = [
            f'https://www.{domain}',
            f'https://{domain}',
            f'http://www.{domain}',
            f'http://{domain}'
        ]

        for url in possible_urls:
            try:
                response = self.session.get(url, timeout=10, allow_redirects=True)
                if response.status_code == 200:
                    return response.url
            except Exception:
                continue

        return ''

    def _extract_info_from_website(self, website, contact_info):
        """Extract company name and social links from website"""
        try:
            response = self.session.get(website, timeout=10)
            if response.status_code != 200:
                return

            soup = BeautifulSoup(response.text, 'html.parser')

            # Try to find company name
            company_selectors = [
                ('meta', {'property': 'og:site_name'}),
                ('meta', {'name': 'application-name'}),
                ('title', {})
            ]

            for tag, attrs in company_selectors:
                element = soup.find(tag, attrs)
                if element:
                    if tag == 'meta':
                        contact_info['company'] = element.get('content', '')
                    else:
                        contact_info['company'] = element.get_text().strip()
                    if contact_info['company']:
                        break

            # Find social media links
            social_patterns = {
                'linkedin_url': r'linkedin\.com/(?:company|in)/([^/\s"\']+)',
                'twitter_handle': r'twitter\.com/([^/\s"\']+)',
                'facebook_url': r'facebook\.com/([^/\s"\']+)',
                'instagram_handle': r'instagram\.com/([^/\s"\']+)'
            }

            # Get all links
            links = soup.find_all('a', href=True)

            for link in links:
                href = link.get('href', '')

                for key, pattern in social_patterns.items():
                    if re.search(pattern, href, re.IGNORECASE):
                        if key.endswith('_handle'):
                            match = re.search(pattern, href, re.IGNORECASE)
                            if match:
                                contact_info[key] = match.group(1)
                        else:
                            contact_info[key] = href
                        break

        except Exception as e:
            log_workflow('WARNING', 'ContactFinder', f'Error extracting from website: {e}')

    def _find_social_media_profiles(self, name, email, contact_info):
        """Search for social media profiles using name and email"""
        # This is a simplified version - in production, you'd use:
        # 1. LinkedIn API
        # 2. Twitter API search
        # 3. Professional search engines like Hunter.io, Clearbit, etc.

        # For now, we'll use heuristic searches
        username = email.split('@')[0]

        # Common username patterns
        possible_usernames = [
            username,
            name.lower().replace(' ', ''),
            name.lower().replace(' ', '_'),
            name.lower().replace(' ', '.')
        ]

        # Try common patterns
        for uname in possible_usernames:
            if not contact_info.get('twitter_handle'):
                contact_info['twitter_handle'] = self._check_twitter_profile(uname)

            if not contact_info.get('instagram_handle'):
                contact_info['instagram_handle'] = self._check_instagram_profile(uname)

    def _check_twitter_profile(self, username):
        """Check if Twitter profile exists"""
        try:
            url = f'https://twitter.com/{username}'
            response = self.session.get(url, timeout=5, allow_redirects=False)
            if response.status_code == 200:
                return username
        except Exception:
            pass
        return ''

    def _check_instagram_profile(self, username):
        """Check if Instagram profile exists"""
        try:
            url = f'https://www.instagram.com/{username}/'
            response = self.session.get(url, timeout=5, allow_redirects=False)
            if response.status_code == 200:
                return username
        except Exception:
            pass
        return ''

    def _search_for_contact_info(self, email, name, contact_info):
        """Use search queries to find additional contact information"""
        # This would integrate with Google Custom Search API or similar
        # For now, we'll use a simplified approach

        search_query = f'"{email}"'
        if name:
            search_query += f' OR "{name}"'

        # In production, you would:
        # 1. Use Google Custom Search API
        # 2. Parse results for social media links
        # 3. Extract additional contact information

        log_workflow('DEBUG', 'ContactFinder',
                    f'Search query prepared: {search_query}')

    def get_contact_by_email(self, email):
        """Retrieve contact from database"""
        return self.db.query(Contact).filter_by(email=email).first()

    def update_contact(self, contact_id, **kwargs):
        """Update contact information"""
        contact = self.db.query(Contact).filter_by(id=contact_id).first()
        if contact:
            for key, value in kwargs.items():
                if hasattr(contact, key):
                    setattr(contact, key, value)
            self.db.commit()
            return contact
        return None

    def close(self):
        """Close database connection"""
        self.db.close()

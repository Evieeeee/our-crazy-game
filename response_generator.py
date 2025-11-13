"""
Response Generator Module
Uses AI to generate personalized responses to events
"""
import anthropic
import openai
from datetime import datetime

import config
from database import SessionLocal, Contact, MonitoredEvent, CalendarEntry, log_workflow


class ResponseGenerator:
    """Generates personalized responses using AI"""

    def __init__(self):
        self.db = SessionLocal()
        self.ai_provider = config.AI_PROVIDER

        if self.ai_provider == 'anthropic':
            self.anthropic_client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
        elif self.ai_provider == 'openai':
            openai.api_key = config.OPENAI_API_KEY

    def generate_response(self, contact, event, calendar_entry=None):
        """
        Generate a personalized response based on the event type

        Args:
            contact: Contact object
            event: MonitoredEvent object
            calendar_entry: Optional CalendarEntry object for context

        Returns:
            dict with 'subject' and 'message' keys
        """
        # Prepare context
        context = self._prepare_context(contact, event, calendar_entry)

        # Generate response based on event type
        if event.event_type == 'blog_post':
            return self._generate_blog_response(context)
        elif event.event_type == 'social_post':
            return self._generate_social_response(context)
        elif event.event_type == 'product':
            return self._generate_product_response(context)
        elif event.event_type == 'reel':
            return self._generate_reel_response(context)
        else:
            return self._generate_generic_response(context)

    def _prepare_context(self, contact, event, calendar_entry):
        """Prepare context for AI prompt"""
        context = {
            'contact_name': contact.name or 'there',
            'contact_email': contact.email,
            'company': contact.company or 'your company',
            'event_type': event.event_type,
            'event_title': event.title,
            'event_content': event.content[:500] if event.content else '',
            'event_url': event.url,
            'platform': event.platform,
            'company_name': config.COMPANY_NAME,
            'has_meeting': False,
            'meeting_date': None
        }

        if calendar_entry:
            context['has_meeting'] = True
            context['meeting_date'] = calendar_entry.event_datetime.strftime('%B %d, %Y')

        return context

    def _generate_blog_response(self, context):
        """Generate response for blog post"""
        prompt = f"""You are writing a personalized, engaging response to a blog post on behalf of {context['company_name']}.

Context:
- Blog Title: {context['event_title']}
- Blog Content Preview: {context['event_content']}
- Author: {context['contact_name']} from {context['company']}
- URL: {context['event_url']}
{"- We have a meeting scheduled with them on " + context['meeting_date'] if context['has_meeting'] else ''}

Write a genuine, personalized comment that:
1. Shows you actually read and understood the content
2. Adds value or insight to the discussion
3. Mentions specific points from the blog
4. Is warm and professional
5. {"Mentions looking forward to the upcoming meeting naturally" if context['has_meeting'] else "Expresses interest in connecting"}
6. Is NOT overly salesy or promotional
7. Is 2-4 sentences long

Write ONLY the comment text, nothing else."""

        message = self._call_ai(prompt)

        return {
            'subject': f'Re: {context["event_title"]}',
            'message': message,
            'platform': context['platform']
        }

    def _generate_social_response(self, context):
        """Generate response for social media post"""
        prompt = f"""You are writing a personalized, engaging response to a social media post on behalf of {context['company_name']}.

Context:
- Platform: {context['platform']}
- Post Content: {context['event_content']}
- Author: {context['contact_name']}
{"- We have a meeting scheduled with them on " + context['meeting_date'] if context['has_meeting'] else ''}

Write a genuine, personalized reply that:
1. Responds authentically to what they posted
2. Shows you engaged with their content
3. Is friendly and conversational
4. {"Subtly mentions looking forward to chatting soon" if context['has_meeting'] else "Shows interest in their work"}
5. Is appropriate for {context['platform']}
6. Is 1-2 sentences (social media style)

Write ONLY the reply text, nothing else."""

        message = self._call_ai(prompt)

        return {
            'subject': '',
            'message': message,
            'platform': context['platform']
        }

    def _generate_product_response(self, context):
        """Generate response for new product announcement"""
        prompt = f"""You are writing a personalized response to a product announcement on behalf of {context['company_name']}.

Context:
- Product: {context['event_title']}
- Details: {context['event_content']}
- Company: {context['company']}
- Contact: {context['contact_name']}
{"- We have a meeting scheduled with them on " + context['meeting_date'] if context['has_meeting'] else ''}

Write a genuine message that:
1. Shows interest in their new product
2. Mentions specific features that caught your attention
3. Is congratulatory and supportive
4. {"References the upcoming meeting" if context['has_meeting'] else "Expresses interest in learning more"}
5. Is professional but warm
6. Is 2-3 sentences

Write ONLY the message text, nothing else."""

        message = self._call_ai(prompt)

        return {
            'subject': f'Congratulations on {context["event_title"]}',
            'message': message,
            'platform': context['platform']
        }

    def _generate_reel_response(self, context):
        """Generate response for Instagram reel or video"""
        prompt = f"""You are writing a personalized response to a reel/video on behalf of {context['company_name']}.

Context:
- Video Title: {context['event_title']}
- Content: {context['event_content']}
- Creator: {context['contact_name']}
{"- We have a meeting scheduled with them on " + context['meeting_date'] if context['has_meeting'] else ''}

Write a genuine comment that:
1. Reacts to the video content specifically
2. Is enthusiastic but authentic
3. {"Mentions excitement about the upcoming meeting" if context['has_meeting'] else "Shows appreciation for their content"}
4. Uses appropriate emoji (1-2 max)
5. Is 1-2 sentences (short, punchy)

Write ONLY the comment text, nothing else."""

        message = self._call_ai(prompt)

        return {
            'subject': '',
            'message': message,
            'platform': context['platform']
        }

    def _generate_generic_response(self, context):
        """Generate generic response for other event types"""
        prompt = f"""You are writing a personalized message on behalf of {context['company_name']}.

Context:
- Event Type: {context['event_type']}
- Title: {context['event_title']}
- Content: {context['event_content']}
- Platform: {context['platform']}
- Contact: {context['contact_name']}
{"- We have a meeting scheduled with them on " + context['meeting_date'] if context['has_meeting'] else ''}

Write a genuine, personalized message that:
1. Responds appropriately to their update
2. Shows genuine interest
3. Is warm and professional
4. {"References the upcoming meeting naturally" if context['has_meeting'] else "Expresses interest in connecting"}
5. Is 2-3 sentences

Write ONLY the message text, nothing else."""

        message = self._call_ai(prompt)

        return {
            'subject': f'Re: {context["event_title"]}',
            'message': message,
            'platform': context['platform']
        }

    def _call_ai(self, prompt):
        """Call AI provider with prompt"""
        try:
            if self.ai_provider == 'anthropic':
                response = self.anthropic_client.messages.create(
                    model="claude-3-5-sonnet-20241022",
                    max_tokens=500,
                    messages=[
                        {"role": "user", "content": prompt}
                    ]
                )
                return response.content[0].text.strip()

            elif self.ai_provider == 'openai':
                response = openai.ChatCompletion.create(
                    model="gpt-4",
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant that writes personalized, genuine responses."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=500,
                    temperature=0.7
                )
                return response.choices[0].message.content.strip()

            else:
                log_workflow('ERROR', 'ResponseGenerator', f'Unknown AI provider: {self.ai_provider}')
                return "Thank you for sharing this!"

        except Exception as e:
            log_workflow('ERROR', 'ResponseGenerator', f'Error calling AI: {e}')
            return "Thank you for sharing this!"

    def generate_batch_responses(self, events):
        """Generate responses for multiple events"""
        responses = []

        for event in events:
            try:
                # Get contact
                contact = self.db.query(Contact).filter_by(id=event.contact_id).first()
                if not contact:
                    continue

                # Get calendar entry if exists
                calendar_entry = self.db.query(CalendarEntry).filter_by(
                    attendee_email=contact.email,
                    processed=False
                ).first()

                # Generate response
                response = self.generate_response(contact, event, calendar_entry)
                response['contact'] = contact
                response['event'] = event
                responses.append(response)

                log_workflow('INFO', 'ResponseGenerator',
                           f'Generated response for {contact.email} - {event.event_type}')

            except Exception as e:
                log_workflow('ERROR', 'ResponseGenerator',
                           f'Error generating response: {e}')
                continue

        return responses

    def close(self):
        """Close database connection"""
        self.db.close()

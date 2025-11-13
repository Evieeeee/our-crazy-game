"""
Main Orchestrator for Calendar Entry Agentic Workflow
Coordinates all modules to create an automated outreach system
"""
import schedule
import time
import logging
from datetime import datetime
import sys

import config
from calendar_detector import CalendarDetector
from contact_finder import ContactFinder
from event_monitor import EventMonitor
from response_generator import ResponseGenerator
from outreach_sender import OutreachSender
from database import log_workflow, SessionLocal, Contact, CalendarEntry, MonitoredEvent


# Setup logging
logging.basicConfig(
    level=getattr(logging, config.LOG_LEVEL),
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(config.LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)


class AgenticWorkflow:
    """Main orchestrator for the agentic workflow"""

    def __init__(self):
        self.calendar_detector = None
        self.contact_finder = None
        self.event_monitor = None
        self.response_generator = None
        self.outreach_sender = None

        logger.info("Initializing Agentic Workflow System")
        log_workflow('INFO', 'Main', 'System starting up')

    def initialize_modules(self):
        """Initialize all modules"""
        try:
            self.calendar_detector = CalendarDetector()
            self.contact_finder = ContactFinder()
            self.event_monitor = EventMonitor()
            self.response_generator = ResponseGenerator()
            self.outreach_sender = OutreachSender()

            logger.info("All modules initialized successfully")
            log_workflow('INFO', 'Main', 'All modules initialized')
            return True

        except Exception as e:
            logger.error(f"Error initializing modules: {e}")
            log_workflow('ERROR', 'Main', f'Module initialization failed: {e}')
            return False

    def process_calendar_entries(self):
        """Step 1: Detect and process new calendar entries"""
        logger.info("=" * 60)
        logger.info("STEP 1: Detecting new calendar entries")
        logger.info("=" * 60)

        try:
            # Get new calendar entries
            new_entries = self.calendar_detector.get_new_calendar_entries()

            if not new_entries:
                logger.info("No new calendar entries found")
                return

            logger.info(f"Found {len(new_entries)} new calendar entries")

            # Process each entry
            for entry in new_entries:
                logger.info(f"Processing: {entry.title} - {entry.attendee_email}")

                # Step 2: Find contact information
                contact = self.contact_finder.find_contact_info(
                    entry.attendee_email,
                    entry.attendee_name
                )

                if contact:
                    logger.info(f"  ✓ Contact info found: {contact.website or 'No website'}")

                    # Mark calendar entry as processed
                    self.calendar_detector.mark_as_processed(entry.id)
                else:
                    logger.warning(f"  ✗ Could not find contact info")

        except Exception as e:
            logger.error(f"Error processing calendar entries: {e}")
            log_workflow('ERROR', 'Main', f'Calendar processing error: {e}')

    def monitor_contacts(self):
        """Step 3 & 4: Monitor contacts for events"""
        logger.info("=" * 60)
        logger.info("STEP 2: Monitoring contacts for events")
        logger.info("=" * 60)

        try:
            db = SessionLocal()

            # Get all contacts
            contacts = db.query(Contact).all()

            if not contacts:
                logger.info("No contacts to monitor")
                db.close()
                return

            logger.info(f"Monitoring {len(contacts)} contacts")

            total_events = 0

            for contact in contacts:
                logger.info(f"Monitoring: {contact.email}")

                # Monitor for events
                events = self.event_monitor.monitor_contact(contact)

                if events:
                    logger.info(f"  ✓ Found {len(events)} new events")
                    total_events += len(events)
                else:
                    logger.info(f"  - No new events")

            logger.info(f"Total new events detected: {total_events}")

            db.close()

        except Exception as e:
            logger.error(f"Error monitoring contacts: {e}")
            log_workflow('ERROR', 'Main', f'Monitoring error: {e}')

    def generate_and_send_responses(self):
        """Step 5: Generate and send personalized responses"""
        logger.info("=" * 60)
        logger.info("STEP 3: Generating and sending responses")
        logger.info("=" * 60)

        try:
            # Get unprocessed events
            unprocessed_events = self.event_monitor.get_unprocessed_events()

            if not unprocessed_events:
                logger.info("No events to process")
                return

            logger.info(f"Processing {len(unprocessed_events)} events")

            # Generate responses
            responses = self.response_generator.generate_batch_responses(unprocessed_events)

            logger.info(f"Generated {len(responses)} responses")

            # Send responses
            results = self.outreach_sender.send_batch(responses)

            logger.info(f"Sent {results['success']} messages, {results['failed']} failed")

            # Mark events as processed
            for event in unprocessed_events:
                self.event_monitor.mark_as_processed(event.id)

        except Exception as e:
            logger.error(f"Error generating/sending responses: {e}")
            log_workflow('ERROR', 'Main', f'Response generation error: {e}')

    def run_workflow_cycle(self):
        """Run one complete workflow cycle"""
        logger.info("\n" + "=" * 60)
        logger.info(f"Starting workflow cycle at {datetime.now()}")
        logger.info("=" * 60 + "\n")

        try:
            # Step 1: Process calendar entries
            self.process_calendar_entries()

            # Step 2: Monitor contacts for events
            self.monitor_contacts()

            # Step 3: Generate and send responses
            self.generate_and_send_responses()

            logger.info("\n" + "=" * 60)
            logger.info("Workflow cycle completed successfully")
            logger.info("=" * 60 + "\n")

        except Exception as e:
            logger.error(f"Error in workflow cycle: {e}")
            log_workflow('ERROR', 'Main', f'Workflow cycle error: {e}')

    def run_once(self):
        """Run workflow once and exit"""
        logger.info("Running workflow in one-shot mode")

        if not self.initialize_modules():
            logger.error("Failed to initialize modules")
            return

        self.run_workflow_cycle()

        # Cleanup
        self.cleanup()

        logger.info("Workflow completed")

    def run_continuous(self):
        """Run workflow continuously on schedule"""
        logger.info("Starting workflow in continuous mode")

        if not self.initialize_modules():
            logger.error("Failed to initialize modules")
            return

        # Schedule calendar checks
        schedule.every(config.CALENDAR_CHECK_INTERVAL).seconds.do(
            self.process_calendar_entries
        )

        # Schedule event monitoring
        schedule.every(config.EVENT_CHECK_INTERVAL).seconds.do(
            self.monitor_contacts
        )

        # Schedule response generation (runs after monitoring)
        schedule.every(config.EVENT_CHECK_INTERVAL).seconds.do(
            self.generate_and_send_responses
        )

        logger.info(f"Workflow scheduled:")
        logger.info(f"  - Calendar check: every {config.CALENDAR_CHECK_INTERVAL} seconds")
        logger.info(f"  - Event monitoring: every {config.EVENT_CHECK_INTERVAL} seconds")
        logger.info(f"  - Response generation: every {config.EVENT_CHECK_INTERVAL} seconds")

        # Run immediately once
        self.run_workflow_cycle()

        # Then run on schedule
        try:
            while True:
                schedule.run_pending()
                time.sleep(1)

        except KeyboardInterrupt:
            logger.info("\nShutting down workflow...")
            self.cleanup()

    def cleanup(self):
        """Cleanup resources"""
        logger.info("Cleaning up resources")

        if self.calendar_detector:
            self.calendar_detector.close()
        if self.contact_finder:
            self.contact_finder.close()
        if self.event_monitor:
            self.event_monitor.close()
        if self.response_generator:
            self.response_generator.close()
        if self.outreach_sender:
            self.outreach_sender.close()

        log_workflow('INFO', 'Main', 'System shutdown')


def main():
    """Main entry point"""
    import argparse

    parser = argparse.ArgumentParser(
        description='Agentic Workflow for Calendar-based Automated Outreach'
    )
    parser.add_argument(
        '--mode',
        choices=['once', 'continuous'],
        default='once',
        help='Run mode: once (single run) or continuous (scheduled)'
    )

    args = parser.parse_args()

    workflow = AgenticWorkflow()

    if args.mode == 'once':
        workflow.run_once()
    else:
        workflow.run_continuous()


if __name__ == '__main__':
    main()

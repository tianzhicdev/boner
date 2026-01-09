import logging
from datetime import datetime, date
from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger
import pytz

logger = logging.getLogger(__name__)

# Global scheduler instance
scheduler = None
flask_app = None


def init_scheduler(app):
    """Initialize the background scheduler with Flask app context."""
    global scheduler, flask_app

    flask_app = app
    scheduler = BackgroundScheduler()

    # Run every minute to check for pending digests
    scheduler.add_job(
        process_pending_digests,
        CronTrigger(minute='*'),
        id='digest_processor',
        replace_existing=True,
        max_instances=1
    )

    scheduler.start()
    logger.info("Scheduler started - checking for digests every minute")


def get_due_subscriptions(now_utc: datetime):
    """
    Find active subscriptions that are due for processing.

    A subscription is due if:
    1. It's active
    2. Current time in the user's timezone matches their send_time (within the minute)
    3. No execution exists for today yet, OR execution is in 'pending' status
    """
    from app import db
    from app.models import Subscription, Execution

    due_subscriptions = []

    # Get all active subscriptions
    active_subscriptions = Subscription.query.filter_by(active=True).all()

    for sub in active_subscriptions:
        try:
            # Convert current UTC time to user's timezone
            user_tz = pytz.timezone(sub.timezone)
            now_in_user_tz = now_utc.replace(tzinfo=pytz.UTC).astimezone(user_tz)

            # Check if current time matches send_time (same hour and minute)
            if (now_in_user_tz.hour == sub.send_time.hour and
                    now_in_user_tz.minute == sub.send_time.minute):

                # Get today's date in user's timezone
                today_user_tz = now_in_user_tz.date()

                # Check if execution exists for today
                execution = Execution.query.filter_by(
                    subscription_id=sub.id,
                    scheduled_date=today_user_tz
                ).first()

                # Only process if no execution or execution is pending
                if not execution or execution.status == 'pending':
                    due_subscriptions.append((sub, today_user_tz))
                    logger.debug(f"Subscription {sub.id} is due for processing")

        except Exception as e:
            logger.error(f"Error checking subscription {sub.id}: {e}")

    return due_subscriptions


def get_or_create_execution(subscription_id: str, scheduled_date: date):
    """Get existing execution or create a new one."""
    from app import db
    from app.models import Execution

    execution = Execution.query.filter_by(
        subscription_id=subscription_id,
        scheduled_date=scheduled_date
    ).first()

    if not execution:
        execution = Execution(
            subscription_id=subscription_id,
            scheduled_date=scheduled_date,
            status='pending'
        )
        db.session.add(execution)
        db.session.commit()
        logger.info(f"Created new execution for subscription {subscription_id} on {scheduled_date}")

    return execution


def update_execution_status(execution_id: str, status: str, result: str = None):
    """Update execution status and result."""
    from app import db
    from app.models import Execution

    execution = Execution.query.get(execution_id)
    if execution:
        execution.status = status
        if result is not None:
            execution.result = result
        execution.updated_at = datetime.utcnow()
        db.session.commit()
        logger.info(f"Updated execution {execution_id} status to {status}")


def process_single_digest(subscription, execution):
    """
    Generate and send a single digest.

    Args:
        subscription: Subscription model instance
        execution: Execution model instance
    """
    from app.services.digest import generate_digest_content
    from app.services.email import send_digest_email

    try:
        # Update status to processing
        update_execution_status(execution.id, 'processing')

        logger.info(f"Processing digest for subscription {subscription.id}")

        # Step 1: Generate content using xAI
        content = generate_digest_content(subscription.prompt)

        # Step 2: Send email
        send_digest_email(
            to_email=subscription.email,
            prompt=subscription.prompt,
            content=content,
            subscription_id=subscription.id
        )

        # Mark as sent
        update_execution_status(execution.id, 'sent', result=content)
        logger.info(f"Successfully sent digest for subscription {subscription.id}")

    except Exception as e:
        error_msg = str(e)
        update_execution_status(execution.id, 'failed', result=error_msg)
        logger.error(f"Failed to process digest {execution.id}: {e}")


def process_pending_digests():
    """
    Runs every minute. Finds subscriptions that should be processed now.
    """
    global flask_app

    if not flask_app:
        logger.error("Flask app not initialized")
        return

    with flask_app.app_context():
        try:
            now_utc = datetime.utcnow()
            logger.debug(f"Checking for pending digests at {now_utc}")

            due_subscriptions = get_due_subscriptions(now_utc)

            if due_subscriptions:
                logger.info(f"Found {len(due_subscriptions)} subscriptions due for processing")

            for sub, scheduled_date in due_subscriptions:
                # Create execution record if not exists
                execution = get_or_create_execution(sub.id, scheduled_date)

                if execution.status == 'pending':
                    process_single_digest(sub, execution)

        except Exception as e:
            logger.error(f"Error in process_pending_digests: {e}")

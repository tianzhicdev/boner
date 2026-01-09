import re
from datetime import datetime
from flask import Blueprint, request, jsonify
from email_validator import validate_email, EmailNotValidError
import pytz

from app import db
from app.models import Subscription

subscriptions_bp = Blueprint('subscriptions', __name__)

# Common timezones for the dropdown
COMMON_TIMEZONES = [
    'America/New_York',
    'America/Chicago',
    'America/Denver',
    'America/Los_Angeles',
    'America/Anchorage',
    'Pacific/Honolulu',
    'America/Toronto',
    'America/Vancouver',
    'Europe/London',
    'Europe/Paris',
    'Europe/Berlin',
    'Europe/Moscow',
    'Asia/Dubai',
    'Asia/Kolkata',
    'Asia/Bangkok',
    'Asia/Singapore',
    'Asia/Hong_Kong',
    'Asia/Shanghai',
    'Asia/Tokyo',
    'Asia/Seoul',
    'Australia/Sydney',
    'Australia/Melbourne',
    'Pacific/Auckland',
    'UTC',
]


def validate_subscription_data(data):
    """Validate subscription input data."""
    errors = []

    # Email validation
    email = data.get('email', '').strip()
    if not email:
        errors.append('Email is required')
    else:
        try:
            validate_email(email)
        except EmailNotValidError:
            errors.append('Invalid email format')

    # Prompt validation
    prompt = data.get('prompt', '').strip()
    if not prompt:
        errors.append('Prompt is required')
    elif len(prompt) < 1:
        errors.append('Prompt must be at least 1 character')
    elif len(prompt) > 2000:
        errors.append('Prompt must be at most 2000 characters')

    # Send time validation (HH:MM format)
    send_time = data.get('send_time', '').strip()
    if not send_time:
        errors.append('Send time is required')
    elif not re.match(r'^([01]?[0-9]|2[0-3]):[0-5][0-9]$', send_time):
        errors.append('Send time must be in HH:MM format (24-hour)')

    # Timezone validation
    timezone = data.get('timezone', '').strip()
    if not timezone:
        errors.append('Timezone is required')
    else:
        try:
            pytz.timezone(timezone)
        except pytz.UnknownTimeZoneError:
            errors.append('Invalid timezone')

    return errors


@subscriptions_bp.route('/subscriptions', methods=['POST'])
def create_subscription():
    """Create a new subscription."""
    data = request.get_json()

    if not data:
        return jsonify({'error': 'Request body is required'}), 400

    # Validate input
    errors = validate_subscription_data(data)
    if errors:
        return jsonify({'errors': errors}), 400

    # Parse send_time
    send_time_str = data['send_time'].strip()
    send_time = datetime.strptime(send_time_str, '%H:%M').time()

    # Create subscription
    subscription = Subscription(
        email=data['email'].strip().lower(),
        prompt=data['prompt'].strip(),
        send_time=send_time,
        timezone=data['timezone'].strip(),
        active=True
    )

    db.session.add(subscription)
    db.session.commit()

    response = subscription.to_dict()
    response['message'] = 'Subscription created. You will receive your first digest tomorrow.'

    return jsonify(response), 201


@subscriptions_bp.route('/subscriptions/<subscription_id>', methods=['GET'])
def get_subscription(subscription_id):
    """Get subscription details."""
    subscription = Subscription.query.get(subscription_id)

    if not subscription:
        return jsonify({'error': 'Subscription not found'}), 404

    return jsonify(subscription.to_dict())


@subscriptions_bp.route('/subscriptions/<subscription_id>', methods=['DELETE'])
def delete_subscription(subscription_id):
    """Delete (unsubscribe) a subscription."""
    subscription = Subscription.query.get(subscription_id)

    if not subscription:
        return jsonify({'error': 'Subscription not found'}), 404

    db.session.delete(subscription)
    db.session.commit()

    return jsonify({'message': 'Successfully unsubscribed'}), 200


@subscriptions_bp.route('/subscriptions/<subscription_id>/deactivate', methods=['POST'])
def deactivate_subscription(subscription_id):
    """Deactivate a subscription (soft delete)."""
    subscription = Subscription.query.get(subscription_id)

    if not subscription:
        return jsonify({'error': 'Subscription not found'}), 404

    subscription.active = False
    db.session.commit()

    return jsonify({'message': 'Subscription deactivated', 'subscription': subscription.to_dict()}), 200


@subscriptions_bp.route('/timezones', methods=['GET'])
def get_timezones():
    """Return list of common timezones."""
    return jsonify({'timezones': COMMON_TIMEZONES})

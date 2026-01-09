import os
import logging
import resend

logger = logging.getLogger(__name__)


def send_digest_email(to_email: str, prompt: str, content: str, subscription_id: str) -> bool:
    """
    Send the digest email via Resend.

    Args:
        to_email: Recipient email address
        prompt: The subscription prompt (for subject line)
        content: HTML content of the digest
        subscription_id: Subscription ID for unsubscribe link

    Returns:
        True if email sent successfully, False otherwise
    """
    api_key = os.getenv("RESEND_API_KEY")
    if not api_key:
        logger.warning("RESEND_API_KEY not set, skipping email send")
        return False

    resend.api_key = api_key

    app_url = os.getenv("APP_URL", "http://localhost:3000")
    from_email = os.getenv("FROM_EMAIL", "Daily Digest <digest@yourdomain.com>")

    # Truncate prompt for subject line
    subject_prompt = prompt[:50] + "..." if len(prompt) > 50 else prompt

    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 600px; margin: 0 auto; padding: 20px; background-color: #f9fafb;">
    <div style="background-color: white; border-radius: 8px; padding: 30px; box-shadow: 0 1px 3px rgba(0,0,0,0.1);">
        <h1 style="color: #1f2937; border-bottom: 2px solid #3b82f6; padding-bottom: 10px; margin-top: 0;">
            Your Daily Digest
        </h1>

        <p style="color: #6b7280; font-size: 14px; margin-bottom: 20px;">
            <strong>Topic:</strong> {prompt}
        </p>

        <div style="margin: 20px 0; color: #374151; line-height: 1.6;">
            {content}
        </div>
    </div>

    <div style="margin-top: 20px; padding-top: 20px; border-top: 1px solid #e5e7eb; text-align: center;">
        <p style="color: #9ca3af; font-size: 12px; margin: 0;">
            You're receiving this email because you subscribed to a daily digest.
        </p>
        <p style="margin: 10px 0;">
            <a href="{app_url}/unsubscribe/{subscription_id}"
               style="color: #6b7280; font-size: 12px; text-decoration: underline;">
                Unsubscribe
            </a>
        </p>
    </div>
</body>
</html>
"""

    try:
        response = resend.Emails.send({
            "from": from_email,
            "to": to_email,
            "subject": f"Daily Digest: {subject_prompt}",
            "html": html_content,
        })

        logger.info(f"Email sent successfully to {to_email}, id: {response.get('id')}")
        return True

    except Exception as e:
        logger.error(f"Failed to send email to {to_email}: {e}")
        raise

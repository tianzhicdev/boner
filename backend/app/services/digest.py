import os
import logging
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


def generate_digest_content(prompt: str) -> str:
    """
    Use xAI to search and generate a digest based on user's prompt.

    Args:
        prompt: The user's topic/interest prompt

    Returns:
        HTML-formatted digest content
    """
    try:
        from xai_sdk import Client
        from xai_sdk.chat import user, system
        from xai_sdk.search import SearchParameters

        api_key = os.getenv("XAI_API_KEY")
        if not api_key:
            raise ValueError("XAI_API_KEY environment variable is not set")

        client = Client(api_key=api_key)

        today = datetime.now().strftime("%B %d, %Y")

        system_prompt = f"""You are a daily digest assistant. Today is {today}.

Your task:
1. Search for the most relevant and recent information based on the user's interests
2. Compile a concise, well-organized digest
3. Include key facts, numbers, and developments
4. Keep it scannable - use short paragraphs and bullet points where appropriate
5. Aim for 300-500 words

Format the output as clean HTML suitable for email (use <h2>, <p>, <ul>, <li> tags)."""

        user_prompt = f"""Generate today's digest for the following interests:

{prompt}

Focus on developments from the last 24 hours. Include sources where relevant."""

        chat = client.chat.create(
            model="grok-4",
            search_parameters=SearchParameters(
                mode="auto",
                sources=[
                    {"type": "web"},
                    {"type": "x"},
                    {"type": "news"},
                ],
                return_citations=True,
                from_date=(datetime.now() - timedelta(days=1)).isoformat(),
            ),
        )

        chat.append(system(system_prompt))
        chat.append(user(user_prompt))

        response = chat.sample()
        return response.content

    except ImportError:
        logger.warning("xai_sdk not available, using mock content")
        return _generate_mock_content(prompt)
    except Exception as e:
        logger.error(f"Error generating digest content: {e}")
        raise


def _generate_mock_content(prompt: str) -> str:
    """Generate mock content for testing when xAI SDK is not available."""
    today = datetime.now().strftime("%B %d, %Y")

    return f"""
<h2>Daily Digest - {today}</h2>

<p><strong>Topics:</strong> {prompt}</p>

<h3>Summary</h3>
<p>This is a placeholder digest. In production, this content would be generated
by the xAI API based on real-time search results from the web, X (Twitter),
and news sources.</p>

<h3>Key Points</h3>
<ul>
    <li>Real-time search integration would pull the latest news</li>
    <li>AI-powered summarization would compile key insights</li>
    <li>Citations would be included for source attribution</li>
</ul>

<p><em>Note: Configure your XAI_API_KEY to enable real content generation.</em></p>
"""

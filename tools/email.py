"""
email.py

AITEE HUB Email Intelligence Tool

Generate professional emails for:

- Grant applications
- Funding inquiries
- Partnership requests
- Business proposals
- Investor outreach
- Cold emails
- Follow-up emails
- Thank-you emails
- Meeting requests
- Sponsorship requests
- Customer support
"""

from typing import Annotated


EMAIL_TEMPLATES = {
    "general": (
        "Write a professional business email."
    ),

    "grant": (
        "Write a professional grant application email."
    ),

    "partnership": (
        "Write a professional partnership proposal email."
    ),

    "investor": (
        "Write an investor outreach email."
    ),

    "follow_up": (
        "Write a polite follow-up email."
    ),

    "thank_you": (
        "Write a professional thank-you email."
    ),

    "meeting": (
        "Write an email requesting a meeting."
    ),

    "proposal": (
        "Write an email submitting a proposal."
    ),
}

from langchain_core.tools import tool

@tool
def email_writer(
    purpose: Annotated[
        str,
        "Purpose of the email."
    ],

    recipient: Annotated[
        str,
        "Recipient name or organization."
    ],

    context: Annotated[
        str,
        "Background information for the email."
    ],

    sender: Annotated[
        str,
        "Sender name."
    ] = "AITEE HUB",
):
    """
    Generate a structured prompt for writing
    professional emails.

    Returns instructions that the LLM can use
    to produce the final email.
    """

    template = EMAIL_TEMPLATES.get(
        purpose.lower(),
        EMAIL_TEMPLATES["general"],
    )

    return {
        "purpose": purpose,
        "recipient": recipient,
        "sender": sender,
        "instructions": f"""
{template}

Recipient:
{recipient}

Sender:
{sender}

Context:
{context}

Requirements:

- Professional tone
- Clear subject line
- Personalized greeting
- Well-structured body
- Strong call to action
- Professional closing
""",
    }
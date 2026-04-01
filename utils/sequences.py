"""
RE Follow-Up Sequences Generator
Template-based sequences with OpenAI/OpenRouter enhancement
"""

import os
import re
from typing import Dict

# OpenRouter API configuration
OPENROUTER_API_KEY = os.environ.get('OPENROUTER_API_KEY')
OPENROUTER_MODEL = os.environ.get('OPENROUTER_MODEL', 'openai/gpt-4o-mini')

# Base templates for each channel
# These fire immediately when lead is received

EMAIL_TEMPLATES = {
    "subject": "Re: Your search for {property_type} in {budget} range",
    "day_0": """Hi {name},

Thanks for reaching out about {property_type} in the {budget} range.

I wanted to introduce myself — I'm a real estate professional who specializes in helping buyers like yourself find the right property, not just any property.

A few quick questions:
• What neighborhoods are you considering?
• Any specific must-haves beyond {property_type}?
• Are you working with any other agents currently?

I have some off-market opportunities that might fit your criteria. Would you be open to a quick 15-minute call this week?

Looking forward to connecting.

Best,
{agent_name}""",

    "day_2": """Hi {name},

I found something that might be exactly what you're looking for — a {property_type} in your {budget} range with [specific feature].

The market moves fast on these. Before I send details, are you still actively searching?

Best,
{agent_name}""",

    "day_5": """Hi {name},

Following up on my earlier message. I know your timeline is {timeline} — I want to make sure you have every option available before the right one gets away.

Quick question: Is price the main factor, or are there other considerations I should know about?

Happy to send a custom list if you share what's most important to you.

Best,
{agent_name}"""
}

DM_TEMPLATES = {
    "day_0": """Hey {name}! 👋 I saw you're looking at {property_type} in the {budget} range. I actually have a few off-market opportunities that might be perfect for you. Want me to send you the details?""",

    "day_1": """Hey {name}, I didn't want your search to go cold! 🙌 I just found a {property_type} that checks a lot of boxes. Still interested?""",

    "day_3": """Hey {name}, totally get it if timing isn't right. But if you're still looking at {property_type} in {budget}, I have something that might be exactly what you need. Let me know if you want the details 👀""",

    "day_7": """Hey {name} — one more thing. I have a {property_type} coming on market next week in the {budget} range and wanted to give you first look. Want in?"""
}

SMS_TEMPLATES = {
    "day_0": """Hi {name}, this is {agent_name} — I saw you're looking for a {property_type} in {budget}. I have a few that just hit the market. Want the details?""",

    "day_2": """Hey {name}, following up! {property_type} in {budget} range — are you still searching? I have something you might like.""",

    "day_5": """Hi {name} — {agent_name} here. One of my listings just dropped price on a {property_type} in your range. Can I send you the info?""",

    "day_7": """Hey {name}, I know you said "{timeline}" but I wanted to make sure you didn't miss this one — {property_type}, {budget}, move-in ready. Want the tour?"""
}


def get_agent_name() -> str:
    """Get agent name from environment or return default"""
    return os.environ.get('AGENT_NAME', 'Your Agent')


def generate_icebreaker(lead_context: Dict) -> str:
    """
    Generate a single icebreaker message for initial outreach.
    Used for cold outreach to new leads.
    """
    property_type = lead_context.get('property_type', 'properties')
    budget = lead_context.get('budget', '')
    name = lead_context.get('name', 'there')
    timeline = lead_context.get('timeline', '')
    source = lead_context.get('source', '')
    
    # Personalized icebreakers based on source
    source_icebreakers = {
        "Instagram": f"I saw you're building your presence online — congratulations on your growth! I'd love to show you some investment properties that could complement your brand.",
        "Zillow": f"Your Zillow search caught my attention — you're looking at {property_type} in the {budget} range. I have access to listings you won't find on the portal.",
        "Realtor.com": f"I noticed you've been viewing {property_type} listings. I represent several off-market properties in your range that could save you money.",
        "Facebook": f"Hey {name}! Your posts about {lead_context.get('notes', 'your journey')} really stood out to me. I'd love to show you some properties that might fit your vision.",
        "Referral": f"{lead_context.get('notes', 'A mutual connection')} thought we should connect — I'm glad they did. Let me show you what I've got in the {budget} range.",
        "Website": f"Thanks for filling out our interest form, {name}! I've pulled some {property_type} options in {budget} that match what you're looking for."
    }
    
    # Default icebreaker
    default_icebreaker = f"""Hi {name}! 👋

I noticed you're looking for {property_type} in the {budget} range — that's a smart search.

I have access to off-market listings and new constructions before they hit the public market. Would love to show you what's available.

Interested in a quick call?"""
    
    if source and source in source_icebreakers:
        return source_icebreakers[source]
    
    return default_icebreaker


def generate_email_sequence(lead_context: Dict) -> Dict[str, str]:
    """
    Generate personalized email sequence
    Returns dict with 'day_0', 'day_2', 'day_5', 'day_7' emails
    """
    agent_name = get_agent_name()
    
    return {
        "day_0": EMAIL_TEMPLATES["day_0"].format(
            name=lead_context.get('name', 'there'),
            property_type=lead_context.get('property_type', 'properties'),
            budget=lead_context.get('budget', ''),
            timeline=lead_context.get('timeline', ''),
            agent_name=agent_name
        ),
        "day_2": EMAIL_TEMPLATES["day_2"].format(
            name=lead_context.get('name', 'there'),
            property_type=lead_context.get('property_type', 'properties'),
            budget=lead_context.get('budget', ''),
            agent_name=agent_name
        ),
        "day_5": EMAIL_TEMPLATES["day_5"].format(
            name=lead_context.get('name', 'there'),
            property_type=lead_context.get('property_type', 'properties'),
            budget=lead_context.get('budget', ''),
            timeline=lead_context.get('timeline', ''),
            agent_name=agent_name
        )
    }


def generate_dm_sequence(lead_context: Dict) -> Dict[str, str]:
    """
    Generate personalized DM sequence for Instagram/LinkedIn
    Returns dict with 'day_0', 'day_1', 'day_3', 'day_7' DMs
    """
    return {
        "day_0": DM_TEMPLATES["day_0"].format(
            name=lead_context.get('name', 'there').split()[0],  # First name only
            property_type=lead_context.get('property_type', 'properties'),
            budget=lead_context.get('budget', '')
        ),
        "day_1": DM_TEMPLATES["day_1"].format(
            name=lead_context.get('name', 'there').split()[0],
            property_type=lead_context.get('property_type', 'properties'),
            budget=lead_context.get('budget', '')
        ),
        "day_3": DM_TEMPLATES["day_3"].format(
            name=lead_context.get('name', 'there').split()[0],
            property_type=lead_context.get('property_type', 'properties'),
            budget=lead_context.get('budget', ''),
            timeline=lead_context.get('timeline', '')
        ),
        "day_7": DM_TEMPLATES["day_7"].format(
            name=lead_context.get('name', 'there').split()[0],
            property_type=lead_context.get('property_type', 'properties'),
            budget=lead_context.get('budget', '')
        )
    }


def generate_sms_sequence(lead_context: Dict) -> Dict[str, str]:
    """
    Generate personalized SMS sequence
    Returns dict with 'day_0', 'day_2', 'day_5', 'day_7' texts
    """
    agent_name = get_agent_name()
    
    return {
        "day_0": SMS_TEMPLATES["day_0"].format(
            name=lead_context.get('name', 'there').split()[0],
            property_type=lead_context.get('property_type', 'properties'),
            budget=lead_context.get('budget', ''),
            agent_name=agent_name
        ),
        "day_2": SMS_TEMPLATES["day_2"].format(
            name=lead_context.get('name', 'there').split()[0],
            property_type=lead_context.get('property_type', 'properties'),
            budget=lead_context.get('budget', '')
        ),
        "day_5": SMS_TEMPLATES["day_5"].format(
            name=lead_context.get('name', 'there').split()[0],
            property_type=lead_context.get('property_type', 'properties'),
            budget=lead_context.get('budget', ''),
            agent_name=agent_name
        ),
        "day_7": SMS_TEMPLATES["day_7"].format(
            name=lead_context.get('name', 'there').split()[0],
            property_type=lead_context.get('property_type', 'properties'),
            budget=lead_context.get('budget', ''),
            timeline=lead_context.get('timeline', '')
        )
    }


# OpenRouter enhancement function (optional, for AI-powered personalization)
async def enhance_with_ai(lead_context: Dict, sequence_type: str, base_text: str) -> str:
    """
    Use OpenRouter to enhance base template with AI personalization.
    This is optional and can be called after template generation.
    """
    if not OPENROUTER_API_KEY:
        return base_text
    
    # Implementation would call OpenRouter API here
    # For now, return base template
    return base_text
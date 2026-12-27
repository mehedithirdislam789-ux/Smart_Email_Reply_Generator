"""Deterministic email classification, priority, and tone analysis."""

from dataclasses import dataclass
import re


CATEGORIES = (
    "Job Applications",
    "Interview Invitations",
    "Meeting Requests",
    "Business Inquiries",
    "Customer Complaints",
    "Thank-You Emails",
    "Apology Emails",
    "Follow-Up Emails",
    "Information Requests",
    "Account Support Requests",
    "Invitation Responses",
    "General Communication",
)


CATEGORY_RULES = {
    "Job Applications": (
        "application for",
        "apply for",
        "resume",
        "curriculum vitae",
        "cover letter",
        "job opening",
    ),
    "Interview Invitations": (
        "interview",
        "hiring manager",
        "recruitment process",
    ),
    "Meeting Requests": (
        "schedule a meeting",
        "meeting request",
        "meet with",
        "calendar invite",
        "discuss in a meeting",
    ),
    "Business Inquiries": (
        "quotation",
        "business proposal",
        "partnership",
        "pricing",
        "business inquiry",
    ),
    "Customer Complaints": (
        "complaint",
        "dissatisfied",
        "unacceptable",
        "poor service",
        "not working",
        "frustrated",
    ),
    "Thank-You Emails": (
        "thank you",
        "thanks for",
        "grateful",
        "appreciate your help",
    ),
    "Apology Emails": (
        "apologize",
        "apologise",
        "i am sorry",
        "my apologies",
    ),
    "Follow-Up Emails": (
        "following up",
        "follow up",
        "checking in",
        "any update",
        "following our conversation",
    ),
    "Information Requests": (
        "could you explain",
        "more information",
        "please provide details",
        "clarification",
        "information about",
    ),
    "Account Support Requests": (
        "password reset",
        "cannot log in",
        "can't log in",
        "account locked",
        "login issue",
        "account access",
    ),
    "Invitation Responses": (
        "rsvp",
        "accept your invitation",
        "decline your invitation",
        "invitation to attend",
    ),
}


@dataclass(frozen=True)
class Analysis:
    category: str
    priority: str
    incoming_tone: str


def _contains(text: str, phrase: str) -> bool:
    return bool(
        re.search(
            r"(?<!\w)" + re.escape(phrase) + r"(?!\w)",
            text,
        )
    )


def analyze_email(email: str) -> Analysis:
    if not isinstance(email, str) or not email.strip():
        raise ValueError("Enter an email before analyzing it.")

    text = " ".join(email.casefold().split())

    scores = {
        category: sum(
            1 for phrase in phrases if _contains(text, phrase)
        )
        for category, phrases in CATEGORY_RULES.items()
    }

    if any(scores.values()):
        category = max(scores, key=scores.get)
    else:
        category = "General Communication"

    urgent = (
        "urgent",
        "immediately",
        "asap",
        "within one hour",
        "right away",
        "emergency",
    )

    high = (
        "by tomorrow",
        "deadline",
        "time sensitive",
        "as soon as possible",
        "within 24 hours",
    )

    if any(_contains(text, phrase) for phrase in urgent):
        priority = "Urgent"
    elif any(_contains(text, phrase) for phrase in high):
        priority = "High"
    else:
        priority = "Normal"

    frustrated = (
        "frustrated",
        "unacceptable",
        "angry",
        "disappointed",
        "dissatisfied",
        "poor service",
    )

    positive = (
        "thank you",
        "grateful",
        "appreciate",
        "delighted",
        "pleased",
    )

    if any(_contains(text, phrase) for phrase in frustrated):
        incoming_tone = "Frustrated"
    elif priority == "Urgent":
        incoming_tone = "Urgent"
    elif any(_contains(text, phrase) for phrase in positive):
        incoming_tone = "Positive"
    else:
        incoming_tone = "Neutral"

    return Analysis(
        category=category,
        priority=priority,
        incoming_tone=incoming_tone,
    )
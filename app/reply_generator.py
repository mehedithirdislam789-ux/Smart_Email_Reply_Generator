"""Template-based reply generation and basic quality checks."""

import re

from templates import professional, friendly, formal, concise
from app.email_analyzer import CATEGORIES


TONE_MODULES = {
    module.TONE: module
    for module in (
        professional,
        friendly,
        formal,
        concise,
    )
}


SUBJECTS = {
    "Job Applications": "the job application",
    "Interview Invitations": "the interview invitation",
    "Meeting Requests": "the meeting request",
    "Business Inquiries": "your business inquiry",
    "Customer Complaints": "the issue you reported",
    "Thank-You Emails": "your kind message",
    "Apology Emails": "your apology",
    "Follow-Up Emails": "your follow-up",
    "Information Requests": "your request for information",
    "Account Support Requests": "your account support request",
    "Invitation Responses": "the invitation",
    "General Communication": "your message",
}


BODIES = {
    "Job Applications": (
        "I appreciate your interest and will review the details "
        "provided before responding with next steps."
    ),
    "Interview Invitations": (
        "I appreciate the opportunity. Please confirm the proposed "
        "date, time, and any preparation requirements."
    ),
    "Meeting Requests": (
        "I would be happy to discuss this further. "
        "Please share your preferred date and time."
    ),
    "Business Inquiries": (
        "I would be pleased to discuss your requirements. "
        "Please share any relevant specifications or timelines."
    ),
    "Customer Complaints": (
        "I am sorry to hear about your experience. "
        "I take your concerns seriously and would appreciate "
        "further details so the issue can be reviewed."
    ),
    "Thank-You Emails": (
        "Your thoughtful words are much appreciated. "
        "I am glad I could help."
    ),
    "Apology Emails": (
        "Thank you for acknowledging the situation. "
        "I appreciate your message and hope we can move "
        "forward constructively."
    ),
    "Follow-Up Emails": (
        "Thank you for checking in. I will review the matter "
        "and share an update when I have confirmed information."
    ),
    "Information Requests": (
        "I appreciate your question. Please specify any details "
        "you need so I can provide an accurate response."
    ),
    "Account Support Requests": (
        "I understand the access issue. Please use the official "
        "account recovery process and avoid sending passwords "
        "or verification codes by email."
    ),
    "Invitation Responses": (
        "Thank you for the invitation. Please share the event "
        "details so I can confirm my availability."
    ),
    "General Communication": (
        "I appreciate you reaching out. Please let me know "
        "if there is anything specific you would like me to address."
    ),
}


ALTERNATES = (
    "I look forward to hearing from you.",
    "Please let me know if any additional information would be helpful.",
    "Thank you for your time and consideration.",
)


def generate_replies(
    category: str,
    tone: str,
    custom_templates=None,
) -> list[str]:

    if category not in CATEGORIES:
        raise ValueError("Unknown email category.")

    if tone not in TONE_MODULES:
        raise ValueError("Unknown reply tone.")

    module = TONE_MODULES[tone]

    custom = [
        str(template).strip()
        for template in (custom_templates or [])
        if str(template).strip()
    ]

    replies = custom[:3]

    for index in range(3):
        if len(replies) == 3:
            break

        opening = module.OPENINGS[index].format(
            subject=SUBJECTS[category]
        )

        body = BODIES[category]
        extra = ALTERNATES[index]

        if tone == "Concise":
            extra = ""

        reply = (
            f"Hello,\n\n"
            f"{opening}\n\n"
            f"{body}"
        )

        if extra:
            reply += f"\n\n{extra}"

        reply += f"\n\n{module.CLOSINGS[index]}"

        replies.append(reply)

    return replies


def check_quality(reply: str) -> list[str]:
    text = reply.strip()

    if not text:
        return ["Reply is empty."]

    issues = []

    words = re.findall(
        r"\b[\w']+\b",
        text.casefold(),
    )

    greeting_pattern = (
        r"(?im)^\s*"
        r"(dear\b|hello\b|hi\b|"
        r"good (morning|afternoon|evening)\b)"
    )

    if not re.search(greeting_pattern, text):
        issues.append("Consider adding a greeting.")

    closing_pattern = (
        r"(?im)^\s*"
        r"(best|regards|kind regards|sincerely|"
        r"yours|respectfully|thank you|thanks|warm regards)\b"
    )

    if not re.search(closing_pattern, text):
        issues.append("Consider adding a closing.")

    if len(words) < 12:
        issues.append("Reply may be too short.")

    if len(words) > 250:
        issues.append("Reply may be too long.")

    if any(
        words[index] == words[index + 1]
        for index in range(len(words) - 1)
    ):
        issues.append("Check for repeated adjacent words.")

    return issues or ["No basic quality issues detected."]
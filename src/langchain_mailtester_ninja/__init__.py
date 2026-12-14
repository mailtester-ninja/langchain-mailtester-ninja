"""MailTester Ninja tools for LangChain."""

from langchain_core.tools import tool
from mailtester_ninja import (
    MailTester,
    MailTesterError,
    MailTesterKeyError,
    MailTesterRateLimitError,
)

__all__ = ["verify_email_tool"]


@tool("mailtester_verify_email")
def verify_email_tool(email: str) -> dict[str, str]:
    """Check one authorized address with MailTester Ninja. Never proves ownership.

    Args:
        email: One email address, without a display name.

    Returns:
        A status and, only on success, a code (ok, ko or mb).
        Uncertain results and errors must never trigger automatic deletion.
    """
    email = email.strip()
    if (email.count("@") != 1 or not all(email.split("@"))
            or any(c.isspace() or c in ",;<>" for c in email)):
        return {"status": "invalid_input"}
    try:
        result = MailTester(timeout=30).verify(email)
    except MailTesterRateLimitError:
        return {"status": "rate_limited"}
    except MailTesterKeyError:
        return {"status": "configuration_error"}
    except MailTesterError:
        return {"status": "unavailable"}
    if result.code not in ("ok", "ko", "mb"):
        return {"status": "unavailable"}
    return {
        "status": {"ok": "accepted", "ko": "rejected", "mb": "uncertain"}[result.code],
        "code": result.code,
    }

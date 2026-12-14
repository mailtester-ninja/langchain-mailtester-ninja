import asyncio
import json
from unittest.mock import patch

import pytest
from mailtester_ninja import MailTester, MailTesterError
from langchain_mailtester_ninja import verify_email_tool

sample = {"email": "test@example.com"}


@pytest.mark.parametrize("code,status", [
    ("ok", "accepted"), ("ko", "rejected"), ("mb", "uncertain"),
    ("--", "configuration_error"), ("unknown", "unavailable"),
])
def test_verdict(code, status):
    payload = json.dumps({**sample, "code": code, "message": "private text"})
    with patch.object(MailTester, "_get", return_value=(200, payload)) as api:
        result = verify_email_tool.invoke(sample)
        api.assert_called_once_with(sample["email"])
    expected = {"status": status}
    if code in ("ok","ko","mb"):
        expected["code"] = code
    assert result == expected


@pytest.mark.parametrize("email", ["", "@host", "a@", "a@b,other@b", "two words@a", "a@b;c"])
def test_input(email):
    with patch.object(MailTester, "_get") as api:
        assert verify_email_tool.invoke({"email":email}) == {"status":"invalid_input"}
        api.assert_not_called()


@pytest.mark.parametrize("http,status", [
    (429, "rate_limited"), (503, "unavailable"), (200, "unavailable")
])
def test_async_service_error(http, status):
    with patch.object(MailTester, "_get", return_value=(http, "private text")):
        assert asyncio.run(verify_email_tool.ainvoke(sample)) == {"status": status}


def test_network_error():
    with patch.object(MailTester, "_get", side_effect=MailTesterError("private text")):
        assert verify_email_tool.invoke(sample) == {"status":"unavailable"}


def test_schema():
    assert set(verify_email_tool.args) == {"email"}

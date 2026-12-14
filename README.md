# MailTester Ninja for LangChain

Use a [MailTester Ninja](https://mailtester.ninja/) verification result in a LangChain workflow. The tool checks one address per call. You can use it without an LLM or a model provider account.

## Install from the tagged source

Python 3.10+ and Git are required.

```bash
python -m pip install "git+https://github.com/mailtester-ninja/langchain-mailtester-ninja.git@v0.1.0"
```

## Run one check

```python
from langchain_mailtester_ninja import verify_email_tool

result = verify_email_tool.invoke({"email": "test@example.com"})
print(result)
```

The example uses a reserved connection test address. Use an address you control to evaluate live verification. Async callers can use `await verify_email_tool.ainvoke({"email": address})`.

The [Python SDK](https://pypi.org/project/mailtester-ninja/) reads `MAILTESTER_KEY` from the process environment. If unset, the shared free tier allows 10 checks per day per IP, at most one every 30 seconds. A [free token](https://mailtester.ninja/free-email-verification-api/) allows 50 per day at the same pace. Keep the key in server configuration. Never include it in prompts or tool arguments.

## Use with an agent

With LangChain 1.x installed and a tool-capable model already configured:

```python
from langchain.agents import create_agent
from langchain_mailtester_ninja import verify_email_tool

def make_agent(model):
    return create_agent(
        model=model,
        tools=[verify_email_tool],
        system_prompt=(
            "Check only the single address explicitly provided for verification. "
            "Report uncertainty and errors separately. Never infer ownership."
        ),
    )
```

Use application-level authorization and request limits before accepting tool calls. The address is sent to MailTester Ninja. The tool returns only the status and optional code. The agent, model provider or tracing service may log inputs. Check retention settings first. For deterministic routing, call the tool directly.

| Status | Code | Suggested handling |
| --- | --- | --- |
| accepted | ok | Continue to your ownership confirmation step. |
| rejected | ko | Ask for a correction or review the address. |
| uncertain | mb | Keep for review. A catch-all domain can be inconclusive. |
| invalid_input | — | Provide one address without a display name. |
| rate_limited | — | Pause and check your quota. |
| configuration_error | — | Check the server-side key. |
| unavailable | — | Review service availability. No mailbox verdict. |

The tool makes no automatic retries, sends no campaign and changes no contacts. Verification cannot establish consent or prove who owns an inbox.

[Integration guide](https://mailtester.ninja/integrations/langchain/) · [API reference](https://mailtester.ninja/api/) · [Limits](https://mailtester.ninja/verify-emails-unlimited/)

## Development

Run `python -m pip install -e ".[test]"`, then `python -m pytest`. Tests use simulated responses and require no API key. Adapted from the [MIT-licensed LangChain example](https://github.com/mailtester-ninja/mailtester-api-examples/tree/main/ai/langchain).

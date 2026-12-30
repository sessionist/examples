import asyncio
import sys

from dotenv import load_dotenv

# GOOGLE_API_KEY and the three OpenTelemetry settings, from .env.
load_dotenv()

from google.adk.runners import InMemoryRunner
from google.adk.telemetry.setup import maybe_set_otel_providers
from google.genai import types

from support_desk.agent import root_agent

# The whole integration in a script: ADK sets up the exporter the OTEL_* settings describe.
# `adk web` and `adk api_server` do this themselves at startup.
maybe_set_otel_providers()

DEFAULT_QUESTION = "Order A-1002 arrived but I never opened the box. Can I get a refund?"


async def main() -> None:
    # Ask one question from the command line, or the default one.
    question = " ".join(sys.argv[1:]) or DEFAULT_QUESTION

    runner = InMemoryRunner(agent=root_agent, app_name="support_desk")
    session = await runner.session_service.create_session(app_name="support_desk", user_id="user")
    message = types.Content(role="user", parts=[types.Part(text=question)])

    async for event in runner.run_async(user_id="user", session_id=session.id, new_message=message):
        # The reviewer's reply is a final response too; print only the desk agent's.
        if event.author == root_agent.name and event.is_final_response() and event.content and event.content.parts:
            print("".join(part.text or "" for part in event.content.parts if not part.thought))


asyncio.run(main())

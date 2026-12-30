import asyncio
import sys

from dotenv import load_dotenv

# OPENAI_API_KEY, from .env.
load_dotenv()

import sessionist_otel  # noqa: E402, F401  (sets up the exporter before the agent is built)

from agent import support_desk  # noqa: E402

DEFAULT_QUESTION = "Order A-1002 arrived but I never opened the box. Can I get a refund?"


async def main() -> None:
    # Ask one question from the command line, or the default one.
    answer = await support_desk.run(" ".join(sys.argv[1:]) or DEFAULT_QUESTION)
    print(answer.text)


asyncio.run(main())

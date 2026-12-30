import sys

from dotenv import load_dotenv

# ANTHROPIC_API_KEY, from .env.
load_dotenv()

import sessionist_otel  # noqa: E402, F401  (records every agent run; imported before the agents are created)

from agent import support_desk  # noqa: E402

DEFAULT_QUESTION = "Order A-1002 arrived but I never opened the box. Can I get a refund?"

# Ask one question from the command line, or the default one.
print(support_desk.run_sync(" ".join(sys.argv[1:]) or DEFAULT_QUESTION).output)

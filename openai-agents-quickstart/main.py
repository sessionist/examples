import sys

from dotenv import load_dotenv

# OPENAI_API_KEY, from .env.
load_dotenv()

import sessionist_otel  # noqa: E402, F401  (records every run to Sessionist; import it before the first run)
from agents import Runner  # noqa: E402

from agent import support_desk  # noqa: E402

DEFAULT_QUESTION = "Order A-1002 arrived but I never opened the box. Can I get a refund?"

# Ask one question from the command line, or the default one.
result = Runner.run_sync(support_desk, " ".join(sys.argv[1:]) or DEFAULT_QUESTION)
print(result.final_output)

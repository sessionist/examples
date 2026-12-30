import sys
import uuid

from dotenv import load_dotenv

# ANTHROPIC_API_KEY, from .env.
load_dotenv()

import sessionist_otel  # noqa: E402, F401  (registers the tracer provider before the first Claude call)
from anthropic import Anthropic  # noqa: E402

from agent import support_desk  # noqa: E402

DEFAULT_QUESTION = "Order A-1002 arrived but I never opened the box. Can I get a refund?"

# The SDK leaves prompts and responses out of its spans unless content mode says otherwise,
# and a conversation id keeps every span of this run together.
client = Anthropic(
    open_telemetry={
        "traces": {"content_mode": "content"},
        "conversation_id": str(uuid.uuid4()),
    }
)

# Ask one question from the command line, or the default one.
print(support_desk(client, " ".join(sys.argv[1:]) or DEFAULT_QUESTION))

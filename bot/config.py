"""Settings for the bot. Change models and limits here, not in the code."""

from pathlib import Path

PROMPTS_DIR = Path(__file__).resolve().parent / "prompts"

# Bedrock model id. The exact id and region are confirmed with Tapestry in Sprint 0.
AGENT_MODEL = "anthropic.claude-sonnet-5-5"

MAX_QUESTION_CHARS = 2000
MAX_OUTPUT_TOKENS = 4000  # per model call
MAX_TOOL_CALLS = 6  # per question. One more and the bot gives up
MAX_ROWS = 200  # rows one query returns to the model at most

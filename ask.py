"""Ask one question in the terminal: uv run python ask.py "How many orders shipped?"
Reads a fake Sterling until real access exists, and calls Bedrock, so AWS credentials must be set."""

import sys
import tempfile
from pathlib import Path

from bot.graph import build_graph
from bot.state import make_deps
from tests.fakes import make_fake_sterling

folder = Path(tempfile.mkdtemp())
make_fake_sterling(folder=folder)
deps = make_deps(database=str(folder / "fake_sterling.db"))
state = build_graph().invoke(input={"question": " ".join(sys.argv[1:])}, context=deps)
print(state["reply"])

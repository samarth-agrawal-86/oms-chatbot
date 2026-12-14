"""Model calls: the chat model, the answer form, and prompt files."""

from langchain_aws import ChatBedrockConverse
from langchain_core.language_models import BaseChatModel
from pydantic import BaseModel

from bot.config import MAX_OUTPUT_TOKENS, PROMPTS_DIR


class OmsAnswer(BaseModel):
    """Your final answer to the user."""

    answered: bool  # false when it declines
    answer: str


def make_chat_model(model: str) -> BaseChatModel:
    return ChatBedrockConverse(model=model, max_tokens=MAX_OUTPUT_TOKENS)


def load_prompt(name: str) -> str:
    return (PROMPTS_DIR / name).read_text(encoding="utf-8")

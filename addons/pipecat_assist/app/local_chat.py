"""Adapt local chat templates and streamed replies to speech."""

from contextvars import ContextVar

from pipecat.services.ollama.llm import OLLamaLLMService
from pipecat.services.openai.llm import OpenAILLMService
from pipecat.utils.text.tagged_llm_text_parser import (
    TaggedLLMTextParsedOutputChunkKind,
    TaggedLLMTextParser,
)


def _visible(chunks) -> str:
    return "".join(part.text for part in chunks if part.kind == TaggedLLMTextParsedOutputChunkKind.TEXT)


def visible_reply(content: str) -> str:
    """Keep normal text, including literal tags occurring later in an answer."""
    parser = TaggedLLMTextParser("<think>", "</think>")
    return _visible(parser.parse_next_chunk(content)) + _visible(parser.flush())


_parser: ContextVar[TaggedLLMTextParser | None] = ContextVar("local_reply_parser", default=None)


class _LocalSpeech:
    """Filter before Pipecat emits text to RTVI, speech synthesis or memory."""

    async def _process_context(self, context):
        # A cancelled request and its replacement must never share a partial tag.
        parser = TaggedLLMTextParser("<think>", "</think>")
        token = _parser.set(parser)
        try:
            await super()._process_context(context)
            if tail := _visible(parser.flush()):
                await super()._push_llm_text(tail)
        finally:
            _parser.reset(token)

    async def _push_llm_text(self, text: str):
        parser = _parser.get()
        if parser is not None:
            text = _visible(parser.parse_next_chunk(text))
        if text:
            await super()._push_llm_text(text)


class LocalOpenAIService(_LocalSpeech, OpenAILLMService):
    """OpenAI-compatible endpoint with spoken replies."""

    supports_developer_role = False


class LocalOllamaService(_LocalSpeech, OLLamaLLMService):
    """Ollama endpoint with spoken replies."""

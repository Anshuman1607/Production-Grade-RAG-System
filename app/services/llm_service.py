import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage
from app.models.response_models import ScoredChunk
from app.core.config import settings
from app.core.logging import logger

class LLMService:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            openai_api_key=settings.OPENAI_API_KEY or os.environ.get("OPENAI_API_KEY"),
            streaming=True
        )

    def _build_context(self, chunks: list[ScoredChunk]) -> str:
        context_parts = []
        for i, chunk in enumerate(chunks):
            context_parts.append(f"--- Document {i+1} ---\n{chunk.text}\n")
        return "\n".join(context_parts)

    def _build_messages(self, query: str, context: str, history: list[dict]) -> list:
        system_prompt = (
            "You are an expert developer assistant. Answer the user's question based "
            "ONLY on the provided context. If the context does not contain the answer, "
            "say 'I don't have enough information to answer that.' Do not hallucinate."
            "\n\nContext:\n" + context
        )
        
        messages = [SystemMessage(content=system_prompt)]
        
        for msg in history[-5:]: # Keep last 5 turns
            if msg["role"] == "user":
                messages.append(HumanMessage(content=msg["content"]))
            elif msg["role"] == "assistant":
                messages.append(AIMessage(content=msg["content"]))
                
        messages.append(HumanMessage(content=query))
        return messages

    async def astream_answer(self, query: str, chunks: list[ScoredChunk], history: list[dict]):
        logger.info("Generating streaming response from LLM.")
        context = self._build_context(chunks)
        messages = self._build_messages(query, context, history)
        
        async for chunk in self.llm.astream(messages):
            yield chunk.content

llm_service = LLMService()

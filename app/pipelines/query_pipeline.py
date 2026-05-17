import json
from app.services.retrieval_service import retrieval_service
from app.services.rerank_service import rerank_service
from app.services.llm_service import llm_service
from app.services.chat_history_service import chat_history_service
from app.core.logging import logger

class QueryPipeline:
    async def astream_query(self, session_id: str, query: str):
        logger.info(f"Starting query pipeline for session {session_id}")
        
        # 1. Retrieve history
        history = chat_history_service.get_history(session_id)
        
        # 2. Hybrid Retrieval
        candidates = retrieval_service.hybrid_search(query)
        
        # 3. Rerank
        if candidates:
            top_chunks = rerank_service.rerank_candidates(query, candidates)
        else:
            logger.warning("No candidates found in retrieval phase.")
            top_chunks = []
            
        # 4. Generate & Stream
        full_response = ""
        try:
            async for token in llm_service.astream_answer(query, top_chunks, history):
                full_response += token
                yield token
        except Exception as e:
            logger.error(f"Error during LLM generation: {e}")
            raise e
            
        # 5. Save to history
        chat_history_service.add_message(session_id, "user", query)
        chat_history_service.add_message(session_id, "assistant", full_response)
        
query_pipeline = QueryPipeline()

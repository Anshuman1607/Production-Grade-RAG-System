import json
from app.db.redis_client import redis_client
from app.core.logging import logger

class ChatHistoryService:
    def __init__(self, ttl: int = 86400):
        # Default TTL is 24 hours
        self.ttl = ttl

    def _get_key(self, session_id: str) -> str:
        return f"chat_history:{session_id}"

    def get_history(self, session_id: str) -> list[dict]:
        """
        Get the conversation history for a session_id.
        Returns a list of dicts: [{"role": "user", "content": "..."}, ...]
        """
        key = self._get_key(session_id)
        try:
            history_json = redis_client.get(key)
            if history_json:
                return json.loads(history_json)
            return []
        except Exception as e:
            logger.error(f"Failed to get chat history for session {session_id}: {e}")
            return []

    def add_message(self, session_id: str, role: str, content: str):
        """
        Add a message to the conversation history.
        """
        key = self._get_key(session_id)
        history = self.get_history(session_id)
        history.append({"role": role, "content": content})
        
        try:
            redis_client.setex(key, self.ttl, json.dumps(history))
        except Exception as e:
            logger.error(f"Failed to save chat history for session {session_id}: {e}")

chat_history_service = ChatHistoryService()

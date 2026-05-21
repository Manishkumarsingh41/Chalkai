"""Memory management and cleanup utilities for the runtime."""

import asyncio
from datetime import datetime, timedelta
from typing import Dict, Any

# Session memory management
ACTIVE_SESSIONS: Dict[str, dict] = {}
SESSION_TIMEOUT = 3600  # 1 hour

async def cleanup_expired_sessions():
    """Remove sessions that have been idle for more than SESSION_TIMEOUT."""
    now = datetime.now()
    expired = [
        session_id
        for session_id, session in ACTIVE_SESSIONS.items()
        if (now - session.get('created_at', now)).total_seconds() > SESSION_TIMEOUT
    ]
    
    for session_id in expired:
        del ACTIVE_SESSIONS[session_id]
        print(f"Cleaned up session {session_id}")
    
    return len(expired)

async def run_memory_cleanup_loop():
    """Periodically clean up expired sessions."""
    while True:
        await asyncio.sleep(300)  # Every 5 minutes
        await cleanup_expired_sessions()

def get_session_memory_stats() -> Dict[str, Any]:
    """Return current memory stats."""
    return {
        'active_sessions': len(ACTIVE_SESSIONS),
        'memory_mb': sum(
            len(str(session).encode()) / (1024 * 1024)
            for session in ACTIVE_SESSIONS.values()
        )
    }

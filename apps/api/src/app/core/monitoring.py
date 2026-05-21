"""
Production monitoring and health checks.
"""

from datetime import datetime
from typing import Dict, Any
import psutil
import os

def get_system_health() -> Dict[str, Any]:
    """Get current system health metrics."""
    return {
        'timestamp': datetime.now().isoformat(),
        'memory_percent': psutil.virtual_memory().percent,
        'cpu_percent': psutil.cpu_percent(interval=1),
        'open_files': len(psutil.Process(os.getpid()).open_files()),
        'uptime_seconds': psutil.Process(os.getpid()).create_time()
    }

def check_api_health() -> Dict[str, Any]:
    """Check backend API health."""
    health = get_system_health()
    health['status'] = 'healthy' if health['memory_percent'] < 80 else 'degraded'
    return health

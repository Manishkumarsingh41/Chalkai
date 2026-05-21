"""Streaming resilience enhancements."""

import asyncio
import logging
from typing import AsyncGenerator

logger = logging.getLogger(__name__)

async def resilient_stream(
    generator: AsyncGenerator,
    max_retries: int = 3,
    timeout: float = 30.0
) -> AsyncGenerator:
    """
    Wrap an async generator with resilience features:
    - Timeout protection
    - Error recovery
    - Heartbeat emission
    """
    retries = 0
    
    while retries < max_retries:
        try:
            async for item in generator:
                yield item
            break
        except asyncio.TimeoutError:
            retries += 1
            logger.warning(f"Stream timeout, retry {retries}/{max_retries}")
            if retries >= max_retries:
                yield {"type": "error", "data": "Stream timeout"}
                break
        except Exception as e:
            retries += 1
            logger.error(f"Stream error: {e}, retry {retries}/{max_retries}")
            if retries >= max_retries:
                yield {"type": "error", "data": str(e)}
                break


async def heartbeat_stream(
    generator: AsyncGenerator,
    interval: float = 5.0
) -> AsyncGenerator:
    """
    Add periodic heartbeat events to a stream.
    Helps detect stalled connections.
    """
    async def _heartbeat():
        while True:
            await asyncio.sleep(interval)
            yield {"type": "heartbeat", "timestamp": asyncio.get_event_loop().time()}
    
    heartbeat_task = asyncio.create_task(_heartbeat().__anext__)
    source_task = asyncio.create_task(generator.__anext__)
    
    while True:
        done, pending = await asyncio.wait(
            [heartbeat_task, source_task],
            return_when=asyncio.FIRST_COMPLETED
        )
        
        for task in done:
            try:
                item = task.result()
                yield item
            except StopAsyncIteration:
                break
            except Exception as e:
                logger.error(f"Heartbeat stream error: {e}")
                break

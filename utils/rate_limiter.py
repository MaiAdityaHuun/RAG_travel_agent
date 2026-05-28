"""
Rate limiting utilities for API calls and web scraping.
Implements decorators for request throttling and retry logic.
"""
import time
import functools
from typing import Callable, Any
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type
)
from config.settings import REQUEST_DELAY_SECONDS, MAX_RETRIES, RETRY_BACKOFF_FACTOR
from utils.logger import setup_logger

logger = setup_logger(__name__)


def rate_limit(delay: float = REQUEST_DELAY_SECONDS):
    """
    Decorator to rate limit function calls.
    
    Args:
        delay: Delay in seconds between calls
        
    Returns:
        Decorated function with rate limiting
    """
    def decorator(func: Callable) -> Callable:
        last_called = [0.0]
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs) -> Any:
            elapsed = time.time() - last_called[0]
            if elapsed < delay:
                sleep_time = delay - elapsed
                logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f}s")
                time.sleep(sleep_time)
            
            result = func(*args, **kwargs)
            last_called[0] = time.time()
            return result
        
        return wrapper
    return decorator


def retry_on_failure(
    max_attempts: int = MAX_RETRIES,
    backoff_factor: int = RETRY_BACKOFF_FACTOR,
    exceptions: tuple = (Exception,)
):
    """
    Decorator to retry function on failure with exponential backoff.
    
    Args:
        max_attempts: Maximum number of retry attempts
        backoff_factor: Multiplier for exponential backoff
        exceptions: Tuple of exception types to retry on
        
    Returns:
        Decorated function with retry logic
    """
    return retry(
        stop=stop_after_attempt(max_attempts),
        wait=wait_exponential(multiplier=backoff_factor, min=1, max=60),
        retry=retry_if_exception_type(exceptions),
        before_sleep=lambda retry_state: logger.warning(
            f"Retry attempt {retry_state.attempt_number}/{max_attempts} "
            f"after error: {retry_state.outcome.exception()}"
        )
    )


class RateLimiter:
    """
    Context manager for rate limiting blocks of code.
    Useful for batch operations.
    """
    
    def __init__(self, delay: float = REQUEST_DELAY_SECONDS):
        """
        Initialize rate limiter.
        
        Args:
            delay: Delay in seconds between operations
        """
        self.delay = delay
        self.last_called = 0.0
    
    def __enter__(self):
        """Enter context manager."""
        elapsed = time.time() - self.last_called
        if elapsed < self.delay:
            sleep_time = self.delay - elapsed
            logger.debug(f"Rate limiting: sleeping for {sleep_time:.2f}s")
            time.sleep(sleep_time)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Exit context manager and update last called time."""
        self.last_called = time.time()
        return False
# Other imports 
import time
import asyncio
import inspect


class CustomTokenBucket:
    """
    The class representing a custom token bucket for rate limiting.

    Attributes
    ----------
    capacity : `int` 
        the amount of tokens a bucket can store.
    refill_rate : `int` 
        the amount of tokens to add per second.
    tokens : `int` 
        amount of tokens at a particular time.
    lock : `asyncio.Lock()`
        asynchronous lock
    last_refill : `float`
        monotonic clock
    """
    
    def __init__(self, 
                 capacity: int, 
                 refill_rate: int, 
                 tokens: int = None,
        ) -> None:
        if not isinstance(capacity, int) or not isinstance(refill_rate, int) or not isinstance(tokens, int) or capacity <= 0 or refill_rate <= 0 or tokens <= 0: 
            raise ValueError('Attributes `capacity`, `refill_rate` and `tokens` have to be greater than zero!') # validate attributes
        
        self.capacity = capacity
        self.tokens = tokens if tokens else capacity
        self.refill_rate = refill_rate
        self.lock = asyncio.Lock()
        self.last_refill = time.monotonic() # to prevent systime time jumps for accuracy
        
    def __setattr__(self, key, value) -> None:
        """
        Overriding `super().__setattr__()` in order to prevent code from
        running something like this:
            ```
            bucket.tokens = ...
            bucket.capacity = ...
            ```
        So that you can not change bucket configuration straight from plain code 
        and break the whole bucket.

        Raises
        ------
        `AttributeError`
        """
        caller_frame = inspect.currentframe().f_back
        caller_self = caller_frame.f_locals.get('self', None) # from where the function was called
        
        if caller_self is not self:
             raise AttributeError('Cannot modify key; the class is frozen!')
            
        super().__setattr__(key, value)

    async def _refill_bucket(self) -> None:
        """
        The function to refill bucket when time passes.\n
        Counts the time that has passed since the last refill and multiplies it by refill rate.
        Then sets last_refill time to `now`

        Parameters
        ----------
        missing

        Returns
        -------
        `None`
        """
        now = time.monotonic() # to prevent systime time jumps for accuracy
        elapsed = now - self.last_refill
        tokens_to_add = elapsed * self.refill_rate
        self.tokens = min(self.capacity, self.tokens + tokens_to_add)
        self.last_refill = now

    async def consume_tokens(self, tokens: int) -> tuple[bool, float]:
        """
        The function consumes a particular amount of tokens, if there're enough of them.
        Returns a tuple, where the first value represents a boolean flag (if the request is allowed)
        and the second value represents an amount of seconds to wait before making next request 
        (0.0 if there're enough tokens).

        Parameters
        ----------
        tokens : `int` (amount of tokens to consume with a request)

        Returns
        -------
        (request_allowed_flag, time_to_wait) : `tuple[bool, float]`
        """
        async with self.lock:
            self._refill_bucket()

            if self.tokens >= tokens:
                self.tokens -= tokens
                return True, 0.0
            else:
                tokens_needed = tokens - self.tokens
                wait_time = tokens_needed / self.refill_rate
                return False, wait_time
            
    async def wait_and_consume(self, tokens: int, max_wait: float = 15.0) -> bool:
        """
        The function tries to consume tokens; if the request is not allowed,   
         it checks the maximum amount of seconds to wait and waits, if it's
        greater than time in which bucket is refilled.

        Parameters
        ----------
        tokens   : `int` (amount of tokens to consume with a request)
        max_wait : `float` (maximum possible amount of seconds to wait, defaults to 15.0 secs)

        Returns
        -------
        consumed_flag : `bool`   
        """
        allowed, wait_time = await self.consume_tokens(tokens)

        if allowed:
            return True

        if wait_time > max_wait:
            return False

        # Wait for tokens to refill
        await asyncio.sleep(wait_time)

        # Try again
        allowed, _ = await self.consume_tokens(tokens)
        return allowed
    

class TokenBucketMaker:
    ...
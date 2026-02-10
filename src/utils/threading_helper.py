"""
Threading Helper
Utilities for running tasks in background threads
"""

import threading
from typing import Callable, Any, Optional
from queue import Queue


class AsyncTask:
    """Wrapper for running functions in background threads with callbacks"""
    
    def __init__(
        self,
        target_function: Callable,
        callback: Optional[Callable] = None,
        error_callback: Optional[Callable] = None,
        args: tuple = (),
        kwargs: dict = None
    ):
        """
        Initialize an async task
        
        Args:
            target_function: Function to run in background
            callback: Function to call on success with result
            error_callback: Function to call on error with exception
            args: Positional arguments for target function
            kwargs: Keyword arguments for target function
        """
        self.target_function = target_function
        self.callback = callback
        self.error_callback = error_callback
        self.args = args
        self.kwargs = kwargs or {}
        self.thread = None
        self._running = False
        self._result = None
        self._error = None
    
    def _run(self):
        """Internal method to run the task"""
        try:
            self._result = self.target_function(*self.args, **self.kwargs)
            if self.callback:
                self.callback(self._result)
        except Exception as e:
            self._error = e
            if self.error_callback:
                self.error_callback(e)
        finally:
            self._running = False
    
    def start(self):
        """Start the task in a background thread"""
        if self._running:
            raise RuntimeError("Task is already running")
        
        self._running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()
    
    def is_running(self) -> bool:
        """Check if task is currently running"""
        return self._running
    
    def join(self, timeout: Optional[float] = None):
        """Wait for task to complete"""
        if self.thread:
            self.thread.join(timeout)
    
    def get_result(self) -> Any:
        """Get the result (blocks until complete)"""
        self.join()
        if self._error:
            raise self._error
        return self._result


class ThreadSafeQueue:
    """Thread-safe queue for passing data between threads"""
    
    def __init__(self):
        self.queue = Queue()
    
    def put(self, item: Any):
        """Add item to queue"""
        self.queue.put(item)
    
    def get(self, block: bool = True, timeout: Optional[float] = None) -> Any:
        """Get item from queue"""
        return self.queue.get(block=block, timeout=timeout)
    
    def empty(self) -> bool:
        """Check if queue is empty"""
        return self.queue.empty()
    
    def size(self) -> int:
        """Get queue size"""
        return self.queue.qsize()


def run_in_thread(func: Callable, *args, **kwargs) -> threading.Thread:
    """
    Simple helper to run a function in a background thread
    
    Args:
        func: Function to run
        *args: Positional arguments
        **kwargs: Keyword arguments
        
    Returns:
        Thread object
    """
    thread = threading.Thread(target=func, args=args, kwargs=kwargs, daemon=True)
    thread.start()
    return thread

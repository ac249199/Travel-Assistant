import asyncio
from threading import Thread, Lock, Event

_loop = None
_thread = None
_lock = Lock()


def _start_loop():

    global _loop, _thread

    with _lock:

        if (
            _loop is not None
            and _thread is not None
            and _thread.is_alive()
            and _loop.is_running()
        ):
            return _loop

        loop = asyncio.new_event_loop()
        ready = Event()

        def run_loop():
            asyncio.set_event_loop(loop)
            ready.set()
            loop.run_forever()

        thread = Thread(
            target=run_loop,
            daemon=True
        )

        thread.start()
        ready.wait()

        _loop = loop
        _thread = thread

        return loop


def run_async(coroutine):

    loop = _start_loop()

    future = asyncio.run_coroutine_threadsafe(
        coroutine,
        loop
    )

    return future.result()

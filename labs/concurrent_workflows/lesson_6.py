import os
import threading
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from multiprocessing import get_context


def thread_demo():
    # A small stand-in for a blocking I/O adapter. No network or file access.
    caller_thread = threading.get_ident()
    with ThreadPoolExecutor(max_workers=2) as pool:
        another_thread = pool.submit(threading.get_ident).result() != caller_thread
        result = pool.submit(sum, range(1000)).result()
    return another_thread, result


def process_demo():
    # Built-in callables are importable/picklable, including in the playground.
    caller_pid = os.getpid()
    with ProcessPoolExecutor(max_workers=2, mp_context=get_context("spawn")) as pool:
        another_process = pool.submit(os.getpid).result() != caller_pid
        futures = [pool.submit(sum, range(n)) for n in (1000, 2000)]
        results = [future.result() for future in futures]
    return another_process, results


if __name__ == "__main__":
    another_thread, result = thread_demo()
    print("thread worker distinct:", another_thread, "| result:", result)
    another_process, results = process_demo()
    print("process worker distinct:", another_process, "| results:", results)

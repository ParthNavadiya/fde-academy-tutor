import math
from dataclasses import dataclass


def full_jitter_ms(failed_attempt, base_ms, cap_ms, sample):
    if type(failed_attempt) is not int or not 1 <= failed_attempt <= 10:
        raise ValueError("failed_attempt must be 1 to 10")
    if type(base_ms) is not int or type(cap_ms) is not int or not 1 <= base_ms <= cap_ms <= 60000:
        raise ValueError("invalid backoff bounds")
    if type(sample) not in (int, float) or not 0 <= sample <= 1 or not math.isfinite(sample):
        raise ValueError("sample must be in [0, 1]")
    window = min(cap_ms, base_ms * 2 ** (failed_attempt - 1))
    return window, math.floor(sample * window)


@dataclass(frozen=True)
class RetryPlan:
    delay_ms: int
    attempt_timeout_ms: int


def plan_retry(failed_attempt, max_attempts, elapsed_ms, budget_ms,
               per_attempt_ms, min_attempt_ms, base_ms, cap_ms, sample):
    window, delay = full_jitter_ms(failed_attempt, base_ms, cap_ms, sample)
    if type(max_attempts) is not int or not 1 <= max_attempts <= 10:
        raise ValueError("max_attempts must be 1 to 10")
    values = (elapsed_ms, budget_ms, per_attempt_ms, min_attempt_ms)
    if any(type(value) is not int for value in values):
        raise ValueError("integer milliseconds required")
    if not (elapsed_ms >= 0 and budget_ms > 0 and 1 <= min_attempt_ms <= per_attempt_ms):
        raise ValueError("invalid deadline or attempt bounds")
    remaining_after_wait = budget_ms - elapsed_ms - delay
    if failed_attempt >= max_attempts or remaining_after_wait < min_attempt_ms:
        return None
    return RetryPlan(delay, min(per_attempt_ms, remaining_after_wait))


if __name__ == "__main__":
    for attempt in range(1, 5):
        window, delay = full_jitter_ms(attempt, 100, 400, 0.5)
        print("failure:", attempt, "| window:", window, "| delay:", delay)
    print("retry plan:", plan_retry(2, 5, 800, 2000, 1000, 200, 100, 400, 0.5))
    print("limited plan:", plan_retry(2, 5, 1500, 2000, 1000, 200, 100, 400, 0.5))
    print("budget exhausted:", plan_retry(2, 5, 1800, 2000, 1000, 200, 100, 400, 0.5))
    print("attempts exhausted:", plan_retry(5, 5, 0, 2000, 1000, 200, 100, 400, 0.5))

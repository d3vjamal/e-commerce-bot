import logging
from requests.exceptions import (
    ConnectionError,
    Timeout,
    HTTPError)

from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception,
    before_sleep_log,
)

# Strictly safe/read-only methods. PUT is intentionally excluded because the
# Express backend uses PUT for resource creation (including /razorpay/order
# and /orders). Callers can opt in via an Idempotency-Key header.
RETRYABLE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})


def is_retryable(exception):

    if isinstance(exception, HTTPError):
        response = getattr(exception, "response", None)
        if response is not None:
            return response.status_code >= 500
        return False

    return isinstance(exception, (ConnectionError, Timeout))


def should_retry_request(method: str, headers=None) -> bool:
    """Return True when an HTTP request is safe to retry automatically."""
    if method.upper() in RETRYABLE_METHODS:
        return True
    if headers:
        return any(k.lower() == "idempotency-key" and v for k, v in headers.items())
    return False


retry_api_call = retry(
    retry=retry_if_exception(is_retryable),
    stop=stop_after_attempt(3),
    wait=wait_exponential(
        multiplier=1,
        min=1,
        max=10,
    ),
    before_sleep=before_sleep_log(
        logging.getLogger(__name__),
        logging.WARNING,
    ),
    reraise=True,
)
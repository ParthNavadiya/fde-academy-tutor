import logging
import re
import sys
from dataclasses import dataclass


class InvalidTicketError(ValueError):
    code = "invalid_ticket"


@dataclass(frozen=True)
class Ticket:
    title: str


def validate_ticket(payload: object) -> Ticket:
    if not isinstance(payload, dict):
        raise InvalidTicketError("ticket must be an object")
    title = payload.get("title")
    if not isinstance(title, str) or not 1 <= len(title.strip()) <= 120:
        raise InvalidTicketError("title must have 1 to 120 characters")
    return Ticket(title.strip())


def handle_ticket(payload: object, request_id: str, logger: logging.Logger) -> str:
    # The ID is assigned by the application; this demo permits only safe synthetic IDs.
    if not isinstance(request_id, str) or not re.fullmatch(r"req-[0-9]{1,8}", request_id):
        raise ValueError("invalid application request ID")
    try:
        validate_ticket(payload)
    except InvalidTicketError as exc:
        logger.warning("ticket.rejected", extra={
            "request_id": request_id, "status": "rejected", "error_code": exc.code
        })
        return "Please provide a valid ticket title."
    logger.info("ticket.accepted", extra={
        "request_id": request_id, "status": "accepted", "error_code": "none"
    })
    return "Ticket validated."


def make_logger(stream):
    logger = logging.Logger("ticket.demo", level=logging.INFO)
    handler = logging.StreamHandler(stream)
    handler.setFormatter(logging.Formatter(
        "%(levelname)s %(message)s request_id=%(request_id)s "
        "status=%(status)s error_code=%(error_code)s"
    ))
    logger.addHandler(handler)
    return logger


if __name__ == "__main__":
    logger = make_logger(sys.stdout)
    print(handle_ticket({"title": " Replace pump "}, "req-1", logger))
    print(handle_ticket({"notes": "private customer details"}, "req-2", logger))

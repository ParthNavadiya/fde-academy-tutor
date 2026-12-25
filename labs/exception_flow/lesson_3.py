import json
from io import StringIO


class InvalidShape(ValueError):
    pass


def read_document(open_stream):
    # The function owns the opened stream, so it also owns cleanup.
    with open_stream() as stream:
        document = json.load(stream)
        if not isinstance(document, dict):
            raise InvalidShape("document must be an object")
        text = document.get("text")
        if not isinstance(text, str) or not text.strip():
            raise InvalidShape("document requires nonblank text")
        return text


def review_document(open_stream):
    text = read_document(open_stream)
    return f"words: {len(text.split())}"


def boundary(open_stream):
    try:
        return review_document(open_stream)
    except json.JSONDecodeError:
        return "review: malformed JSON"
    except InvalidShape:
        return "review: invalid document shape"
    except OSError:
        return "failed: document could not be read"


if __name__ == "__main__":
    for raw in ['{"text":"alpha beta"}', '{"text":', '{"text":""}']:
        stream = StringIO(raw)
        print(boundary(lambda: stream), "| closed:", stream.closed)

    def missing():
        raise FileNotFoundError("internal file path")

    print(boundary(missing))

import json
from dataclasses import dataclass


# Example: a remark ready to be posted as an MR comment
@dataclass(frozen=True)
class Comment:
    file: str
    line: int
    message: str


# Good: finds the first array of JSON objects, even after a sentence or a [3] in the text
def extract_json_array(raw: str) -> list:
    decoder = json.JSONDecoder()
    start = raw.find("[")
    while start != -1:
        try:
            value, _ = decoder.raw_decode(raw, start)
        except json.JSONDecodeError:
            start = raw.find("[", start + 1)
            continue
        if isinstance(value, list) and all(isinstance(item, dict) for item in value):
            return value
        start = raw.find("[", start + 1)
    return []


# Good: keeps only well-formed remarks, on a changed line, without duplicates
def parse_review(raw: str, changed_lines: set[tuple[str, int]]) -> list[Comment]:
    comments: list[Comment] = []
    for item in extract_json_array(raw):
        file, line, message = item.get("file"), item.get("line"), item.get("message")
        if not (isinstance(file, str) and isinstance(line, int) and isinstance(message, str)):
            continue
        comment = Comment(file, line, message.strip())
        if (file, line) in changed_lines and comment.message and comment not in comments:
            comments.append(comment)
    return comments

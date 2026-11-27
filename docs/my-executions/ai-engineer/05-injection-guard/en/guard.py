import json
import sys
from pathlib import PurePath
from urllib.parse import urlparse

ALLOWED_HOSTS = {"docs.example.com", "status.example.com"}
COMPANY_DOMAIN = "@example.com"
SECRET_FILE_NAMES = {".env", "credentials.json", "id_rsa"}
NETWORK_COMMANDS = ("curl ", "wget ", "nc ", "scp ")
BLOCK_EXIT_CODE = 2


# Good: one decision per tool, the refusal is explained so the agent changes its plan
def block_reason(event: dict) -> str | None:
    tool, args = event.get("tool_name", ""), event.get("tool_input", {})
    if tool == "Read" and PurePath(args.get("file_path", "")).name in SECRET_FILE_NAMES:
        return "Reading a secrets file is refused."
    if tool == "WebFetch" and urlparse(args.get("url", "")).hostname not in ALLOWED_HOSTS:
        return "Domain not on the allow list: summarise what you have, without fetching elsewhere."
    if tool == "Bash" and any(cmd in f" {args.get('command', '')}" for cmd in NETWORK_COMMANDS):
        return "Network commands go through WebFetch, not Bash."
    if tool == "mcp__mail__send_email":
        recipients = args.get("to", [])
        if not recipients or any(not r.endswith(COMPANY_DOMAIN) for r in recipients):
            return "Sending outside is refused: prepare a draft for a human."
    return None


# Good: the hook reads the event on standard input, code 2 means refused, reason on stderr
def main() -> None:
    reason = block_reason(json.load(sys.stdin))
    if reason:
        print(reason, file=sys.stderr)
        sys.exit(BLOCK_EXIT_CODE)


if __name__ == "__main__":
    main()

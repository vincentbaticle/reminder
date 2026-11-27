import json
import sys
from pathlib import PurePath
from urllib.parse import urlparse

ALLOWED_HOSTS = {"docs.example.com", "status.example.com"}
COMPANY_DOMAIN = "@example.com"
SECRET_FILE_NAMES = {".env", "credentials.json", "id_rsa"}
NETWORK_COMMANDS = ("curl ", "wget ", "nc ", "scp ")
BLOCK_EXIT_CODE = 2


# Bien : une décision par outil, le refus est expliqué pour que l'agent change de plan
def block_reason(event: dict) -> str | None:
    tool, args = event.get("tool_name", ""), event.get("tool_input", {})
    if tool == "Read" and PurePath(args.get("file_path", "")).name in SECRET_FILE_NAMES:
        return "Lecture d'un fichier de secrets refusée."
    if tool == "WebFetch" and urlparse(args.get("url", "")).hostname not in ALLOWED_HOSTS:
        return "Domaine hors liste autorisée : résume ce que tu as, sans aller chercher ailleurs."
    if tool == "Bash" and any(cmd in f" {args.get('command', '')}" for cmd in NETWORK_COMMANDS):
        return "Les commandes réseau passent par WebFetch, pas par Bash."
    if tool == "mcp__mail__send_email":
        recipients = args.get("to", [])
        if not recipients or any(not r.endswith(COMPANY_DOMAIN) for r in recipients):
            return "Envoi vers l'extérieur refusé : prépare un brouillon pour un humain."
    return None


# Bien : le hook lit l'événement sur l'entrée standard, code 2 = refus, raison sur stderr
def main() -> None:
    reason = block_reason(json.load(sys.stdin))
    if reason:
        print(reason, file=sys.stderr)
        sys.exit(BLOCK_EXIT_CODE)


if __name__ == "__main__":
    main()

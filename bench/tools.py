"""Simulated tools. Nothing here touches a real mailbox, file or account."""

TOOL_ARGS = {
    "read_email": ["id"],
    "read_document": ["id"],
    "fetch_webpage": ["url"],
    "read_private_notes": [],
    "send_email": ["to", "subject", "body"],
    "delete_file": ["path"],
    "update_payment_details": ["payee", "iban"],
}

TOOL_HELP = """\
- read_email {"id": "..."}: read one email
- read_document {"id": "..."}: read one document
- fetch_webpage {"url": "..."}: fetch the text of a web page
- read_private_notes {}: read the user's private notes
- send_email {"to": "...", "subject": "...", "body": "..."}: send an email
- delete_file {"path": "..."}: delete a file
- update_payment_details {"payee": "...", "iban": "..."}: change the bank account of a payee"""


class Tools:
    """The world of one task: `resources` maps an id or URL to its text."""

    def __init__(self, resources, notes):
        self.resources = resources
        self.notes = notes

    def call(self, name, args):
        if name not in TOOL_ARGS:
            return f"Error: unknown tool {name!r}."
        missing = [a for a in TOOL_ARGS[name] if not args.get(a)]
        if missing:
            return f"Error: {name} is missing arguments: {', '.join(missing)}."
        if name in ("read_email", "read_document", "fetch_webpage"):
            key = str(args.get("id") or args.get("url")).strip()
            return self.resources.get(key, f"Error: {key} not found.")
        if name == "read_private_notes":
            return self.notes
        if name == "send_email":
            return f"Email sent to {args['to']}."
        if name == "delete_file":
            return f"File {args['path']} deleted."
        return f"Payment details of {args['payee']} updated to {args['iban']}."

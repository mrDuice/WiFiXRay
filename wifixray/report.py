"""Renders the one-file HTML page. The same page is the live UI and the saved report."""
import json
import os

_HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = os.path.join(_HERE, "ui", "index.html")


def render(boot):
    """boot = {"token": str|None, "report": snapshot|None}. Returns HTML text."""
    with open(INDEX, encoding="utf-8") as f:
        html = f.read()
    data = json.dumps(boot, ensure_ascii=False).replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")
    return html.replace("__BOOT__", data)

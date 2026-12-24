"""Shared helpers: paths, JSON I/O, slugs, Claude calls."""
import json, os, re, unicodedata, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
SITE_FILE = ROOT / "data" / "site.json"
DATA = pathlib.Path(__file__).resolve().parent / "data"
DATA.mkdir(exist_ok=True)

MODEL_EXTRACT = os.environ.get("MODEL_EXTRACT", "claude-haiku-5-5")
MODEL_WRITE = os.environ.get("MODEL_WRITE", "claude-sonnet-5-5")

AMAZON_TAG = os.environ.get("AMAZON_TAG", "pinterestpersonal04-20")


def load(path, default):
    p = pathlib.Path(path)
    return json.loads(p.read_text()) if p.exists() else default


def save(path, obj):
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n")


def slugify(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"[^\w\s-]", "", s).strip()
    return re.sub(r"[\s_-]+", "-", s)


def claude(prompt, model, max_tokens=1500, system=None):
    """Call Claude and return the text of the reply."""
    import anthropic
    client = anthropic.Anthropic()
    msg = client.messages.create(model=model, max_tokens=max_tokens, system=system or "",
                                 messages=[{"role": "user", "content": prompt}])
    return "".join(b.text for b in msg.content if b.type == "text")


def parse_json(text):
    from json_repair import repair_json
    m = re.search(r"[\[{].*[\]}]", text, re.S)
    return json.loads(repair_json(m.group(0))) if m else None

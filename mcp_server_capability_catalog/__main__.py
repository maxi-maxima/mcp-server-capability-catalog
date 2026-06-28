import argparse, json
from pathlib import Path

def collect(paths):
    rows = []
    for path in paths:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        server = data.get("name", Path(path).stem)
        for tool in data.get("tools", []):
            rows.append({"server": server, "tool": tool.get("name", "unknown"), "description": tool.get("description", ""), "risk": tool.get("risk", "unknown"), "tags": tool.get("tags", [])})
    return sorted(rows, key=lambda row: (row["server"], row["tool"]))

def render(rows, query=""):
    if query:
        q = query.lower()
        rows = [r for r in rows if q in (r["server"] + r["tool"] + r["description"] + " ".join(r["tags"])).lower()]
    lines = ["# MCP Server Capability Catalog", "", "| Server | Tool | Risk | Tags | Description |", "|---|---|---:|---|---|"]
    for row in rows:
        lines.append(f"| {row['server']} | {row['tool']} | {row['risk']} | {', '.join(row['tags']) or '-'} | {row['description']} |")
    return "\n".join(lines) + "\n"

def main(argv=None):
    parser = argparse.ArgumentParser(description="Catalog MCP server capabilities")
    parser.add_argument("manifests", nargs="+")
    parser.add_argument("--query", default="")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    rows = collect(args.manifests)
    if args.query:
        q = args.query.lower(); rows = [r for r in rows if q in (r["server"] + r["tool"] + r["description"] + " ".join(r["tags"])).lower()]
    print(json.dumps(rows, indent=2) if args.json else render(rows), end="")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())

"""Per tool: calls and characters of results; plus assistant text/thinking chars. Claude stream-json."""
import collections, json, sys


def mix(path):
    calls, res, names = collections.Counter(), collections.Counter(), {}
    own = collections.Counter()
    for line in open(path, errors="replace"):
        try: ev = json.loads(line)
        except ValueError: continue
        msg = ev.get("message") or {}
        content = msg.get("content") if isinstance(msg, dict) else None
        if not isinstance(content, list): continue
        for part in content:
            kind = part.get("type")
            if ev.get("type") == "assistant" and kind == "tool_use":
                name = part.get("name", "?").replace("mcp__hpcagent_bench__", "")
                if name == "Bash":
                    cmd = str(part.get("input", {}).get("command", "")).split()
                    name = "Bash:" + (cmd[0] if cmd else "")
                calls[name] += 1; names[part.get("id")] = name
            elif ev.get("type") == "assistant" and kind in ("text", "thinking"):
                own[kind] += len(part.get(kind) or "")
            elif kind == "tool_result":
                c = part.get("content"); text = c if isinstance(c, str) else json.dumps(c)
                res[names.get(part.get("tool_use_id"), "?")] += len(text)
    return calls, res, own

#!/usr/bin/env python3
"""Fetch the public SA-MP internet server list from sa-mp.app.

No public JSON API exists on sa-mp.app (checked /api/servers,
/api/servers/internet, /api/v1/servers - all 404). The
https://sa-mp.app/servers/internet page itself embeds the full list as a
JSON array in a `var servers = [...]` script block, so this extracts that
array and writes it, unchanged, to servers-internet.json.
"""
import json
import sys
import urllib.request

URL = "https://sa-mp.app/servers/internet"
OUT = "servers-internet.json"


def extract_servers(html: str):
    marker = "var servers = "
    i = html.find(marker)
    if i < 0:
        raise RuntimeError("servers marker not found in page")
    start = html.find("[", i)
    if start < 0:
        raise RuntimeError("servers array start not found")
    depth = 0
    in_str = False
    esc = False
    for j in range(start, len(html)):
        c = html[j]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == '"':
                in_str = False
        else:
            if c == '"':
                in_str = True
            elif c == "[":
                depth += 1
            elif c == "]":
                depth -= 1
                if depth == 0:
                    return json.loads(html[start : j + 1])
    raise RuntimeError("servers array end not found")


def main():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0 (NisampApp config updater)"})
    with urllib.request.urlopen(req, timeout=60) as r:
        html = r.read().decode("utf-8", errors="ignore")
    servers = extract_servers(html)
    if not isinstance(servers, list) or not servers:
        raise RuntimeError(f"unexpected servers payload: {type(servers)} len={len(servers) if isinstance(servers, list) else 'n/a'}")
    if not all(isinstance(s, dict) and "ip" in s and "port" in s for s in servers):
        raise RuntimeError("servers entries missing ip/port")
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(servers, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(f"wrote {OUT}: {len(servers)} servers")


if __name__ == "__main__":
    sys.exit(main())

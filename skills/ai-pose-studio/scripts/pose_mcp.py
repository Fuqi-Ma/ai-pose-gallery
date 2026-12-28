#!/usr/bin/env python3
"""Minimal stdlib client for the public ai-pose-gallery MCP endpoint.

Usage:
  python pose_mcp.py tools
  python pose_mcp.py call compose_character_recipe '{"mode":"mix","random":true,"style_preset":"fashion","lang":"zh"}'
  python pose_mcp.py call search_poses - < poses.json
  python pose_mcp.py call compose_character_recipe '{"mode":"mix","random":true}' --download-refs ./refs
  python pose_mcp.py call get_gallery_stats

Args are JSON; pass '-' to read the JSON from stdin, or '@file.json' to read it from a file.
"""
import argparse
import json
import os
import sys
import urllib.request

ENDPOINT = os.environ.get("AI_POSE_GALLERY_MCP", "https://ai-pose-gallery.anhao.app/mcp")


def rpc(method, params=None, timeout=90):
    payload = {"jsonrpc": "2.0", "id": 1, "method": method}
    if params is not None:
        payload["params"] = params
    req = urllib.request.Request(
        ENDPOINT,
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "MCP-Protocol-Version": "2025-03-26",
            "User-Agent": "ai-pose-studio-skill/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", "replace")
        ctype = resp.headers.get("Content-Type", "")
    if "text/event-stream" in ctype:
        msgs = [ln[5:].strip() for ln in raw.splitlines() if ln.startswith("data:")]
        raw = msgs[-1] if msgs else "{}"
    data = json.loads(raw)
    if "error" in data:
        raise SystemExit("MCP error: " + json.dumps(data["error"], ensure_ascii=False))
    return data.get("result", {})


def load_args(spec):
    if spec is None:
        return {}
    if spec == "-":
        spec = sys.stdin.read()
    elif spec.startswith("@"):
        with open(spec[1:], "r", encoding="utf-8") as f:
            spec = f.read()
    return json.loads(spec) if spec.strip() else {}


def download_refs(recipe, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    refs = recipe.get("reference_images") or []
    for r in refs:
        url = r.get("image_url") or r.get("thumbnail_url")
        if not url:
            continue
        ext = os.path.splitext(url.split("?")[0])[1] or ".img"
        name = f"{r.get('index', 0)}_{r.get('role', 'ref')}_{r.get('id', 'x')}{ext}"
        dst = os.path.join(out_dir, name)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ai-pose-studio-skill/1.0"})
            with urllib.request.urlopen(req, timeout=60) as resp, open(dst, "wb") as f:
                f.write(resp.read())
            print(f"[saved] {dst}")
        except Exception as e:  # noqa: BLE001
            print(f"[warn] failed to download {url}: {e}", file=sys.stderr)


def main():
    ap = argparse.ArgumentParser(description="Call the ai-pose-gallery MCP endpoint")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("tools", help="List available tools")
    c = sub.add_parser("call", help="Call one tool")
    c.add_argument("tool")
    c.add_argument("args", nargs="?", help="JSON args, '-' for stdin, '@file' for file")
    c.add_argument("--download-refs", metavar="DIR", help="Download reference images from a recipe result")
    c.add_argument("--raw", action="store_true", help="Print the full JSON-RPC result")
    ns = ap.parse_args()

    if ns.cmd == "tools":
        for t in rpc("tools/list").get("tools", []):
            print(f"- {t['name']}: {t.get('description', '').splitlines()[0]}")
        return

    result = rpc("tools/call", {"name": ns.tool, "arguments": load_args(ns.args)})
    if ns.raw:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    if result.get("isError"):
        print("[tool error] " + json.dumps(result.get("content"), ensure_ascii=False), file=sys.stderr)
        raise SystemExit(2)
    json_texts = []
    for block in result.get("content", []):
        if block.get("type") == "text":
            txt = block.get("text", "")
            try:
                obj = json.loads(txt)
            except Exception:  # noqa: BLE001
                print(txt)
                continue
            json_texts.append(obj)
            print(json.dumps(obj, ensure_ascii=False, indent=2))
        elif block.get("type") == "image":
            print(f"[image block] {block.get('mimeType', 'image')} ({len(block.get('data', ''))} b64 chars)")
    if ns.download_refs:
        for obj in json_texts:
            if isinstance(obj, dict) and obj.get("reference_images"):
                download_refs(obj, ns.download_refs)


if __name__ == "__main__":
    main()

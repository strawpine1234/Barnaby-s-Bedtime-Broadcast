"""Talk to the official Blender MCP server over stdio.

python blender/mcp_call.py                      list the tools
python blender/mcp_call.py <tool> [args.json]   call one tool
python blender/mcp_call.py <tool> --code x.py   call a tool whose argument is `code`
"""
import base64
import json
import os
import pathlib
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SERVER = json.loads((ROOT / ".mcp.json").read_text())["mcpServers"]["blender"]


def main(argv):
    proc = subprocess.Popen(
        [SERVER["command"], *SERVER["args"]],
        env={**os.environ, **SERVER.get("env", {})},
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8")

    def send(message):
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", **message}) + "\n")
        proc.stdin.flush()

    def request(number, method, params):
        send({"id": number, "method": method, "params": params})
        for line in proc.stdout:
            reply = json.loads(line)
            if reply.get("id") == number:
                return reply
        raise SystemExit("The Blender MCP server closed the connection")

    try:
        request(1, "initialize", {
            "protocolVersion": "2025-06-18", "capabilities": {},
            "clientInfo": {"name": "local-client", "version": "1"}})
        send({"method": "notifications/initialized"})
        if not argv:
            for tool in request(2, "tools/list", {})["result"]["tools"]:
                args = list(tool["inputSchema"].get("properties", {}))
                print(tool["name"], args, "-", tool.get("description", "").strip().split("\n")[0])
            return 0
        arguments = {}
        if len(argv) > 2 and argv[1] == "--code":
            arguments = {"code": pathlib.Path(argv[2]).read_text(encoding="utf-8")}
        elif len(argv) > 1:
            arguments = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
        reply = request(2, "tools/call", {"name": argv[0], "arguments": arguments})
        if "error" in reply:
            print(reply["error"])
            return 1
        for part in reply["result"]["content"]:
            if part["type"] == "image":
                out = ROOT / "blender" / "last_view.png"
                out.write_bytes(base64.b64decode(part["data"]))
                print("image saved to", out)
            else:
                print(part.get("text", part))
        return 1 if reply["result"].get("isError") else 0
    finally:
        proc.stdin.close()
        proc.terminate()


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

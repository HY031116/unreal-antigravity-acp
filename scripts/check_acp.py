"""Check Antigravity's local ACP handshake over standard input and output."""

import argparse
import json
import queue
import subprocess
import threading


def read_response(stream, responses):
    for line in stream:
        try:
            message = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(message, dict) and message.get("id") == 1:
            responses.put(message)
            return
    responses.put(None)


def initialize(command):
    request = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": 1,
            "clientCapabilities": {},
            "clientInfo": {"name": "unreal-antigravity-acp-check", "version": "1.0"},
        },
    }
    responses = queue.Queue()
    with subprocess.Popen(
        command,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.DEVNULL,
        text=True,
        encoding="utf-8",
        errors="replace",
    ) as agent:
        reader = threading.Thread(
            target=read_response, args=(agent.stdout, responses), daemon=True
        )
        reader.start()
        try:
            agent.stdin.write(json.dumps(request) + "\n")
            agent.stdin.flush()
            return responses.get(timeout=15)
        finally:
            if agent.poll() is None:
                agent.kill()
            agent.wait()
            reader.join(timeout=2)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agy", default="agy", help="Antigravity CLI executable path")
    parser.add_argument("--http-mcp", action="store_true", help="Require HTTP MCP support")
    options = parser.parse_args()

    command = [options.agy, "acp"]
    if options.http_mcp:
        command.append("--process-per-session")

    try:
        response = initialize(command)
    except queue.Empty:
        parser.exit(1, "ACP server did not answer within 15 seconds. Check the ACP log.\n")
    except OSError as error:
        parser.exit(1, f"Could not communicate with the ACP process: {error}\n")

    if response is None:
        parser.exit(1, "ACP server exited before answering. Check the command and ACP log.\n")
    result = response.get("result")
    if not isinstance(result, dict) or result.get("protocolVersion") != 1:
        parser.exit(1, "No compatible ACP protocol version in the initialize response.\n")

    capabilities = result.get("agentCapabilities", {})
    http_mcp = capabilities.get("mcpCapabilities", {}).get("http") is True
    if options.http_mcp and not http_mcp:
        parser.exit(1, "ACP initialized, but the agent did not advertise HTTP MCP support.\n")

    agent = result.get("agentInfo", {})
    print(f"ACP protocol 1 OK | {agent.get('name', 'Unknown agent')} "
          f"{agent.get('version', '')} | HTTP MCP advertised: {http_mcp}")


if __name__ == "__main__":
    main()

# Antigravity for Unreal Assistant

Connect Google Antigravity CLI to the Unreal Assistant panel as a Custom external agent. This skill targets Unreal Engine 5.9 and compatible builds that expose Custom ACP support.

## Use the skill

Clone this repository and place the cloned `unreal-antigravity-acp` folder in your project's `.agents/skills/` directory. In Codex, invoke `$unreal-antigravity-acp` and describe what you want to set up or troubleshoot.

For a manual setup, follow [SKILL.md](SKILL.md). It covers CLI installation, Google sign-in, the two Unreal launch arguments, and checking whether the agent can use Unreal MCP.

## Check the local ACP connection

From the repository root, with Python 3.9 or later and Antigravity CLI available on PATH:

```sh
python scripts/check_acp.py --http-mcp
```

Use `--agy` with the full executable path if the CLI is outside PATH. The check verifies the ACP handshake and advertised HTTP MCP capability. To confirm the editor connection, select an actor in Unreal and ask the Custom agent to report its name using Unreal MCP.

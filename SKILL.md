---
name: unreal-antigravity-acp
description: Install, configure, verify, or troubleshoot Google Antigravity CLI as a Custom external agent in the Unreal Editor Assistant panel. Use for UE 5.9 or compatible builds with Custom ACP support, including missing agy commands, grayed-out Custom agents, sign-in errors, and Unreal MCP tools that do not appear.
---

# Connect Antigravity to Unreal Assistant

Unreal Assistant starts `agy acp` as a local process and uses ACP for the chat session. Unreal MCP supplies editor tools such as reading actor selection. Antigravity CLI includes its own ACP server. Check that the target Unreal build exposes **External Agent > Custom** before installing anything. [Epic external-agent setup](https://dev.epicgames.com/documentation/unreal-engine/run-external-ai-agents-in-the-unreal-assistant-panel-in-unreal-engine) · [Google ACP setup](https://antigravity.google/docs/cli/acp)

## Find or install the CLI

- Reuse an existing CLI if `agy --version` and `agy acp --help` succeed. On Windows, locate it with `(Get-Command agy.exe -ErrorAction SilentlyContinue).Source` and check `$env:LOCALAPPDATA\agy\bin\agy.exe` if PATH lookup fails. On macOS and Linux, use `command -v agy` and check `$HOME/.local/bin/agy` if needed.
- If the user wants installation and the CLI is missing, use Google's installer for the current OS. If the CLI is present but lacks `acp` or a needed flag, update it using Google's supported flow. Recheck the installed binary by absolute path. [Google installation guide](https://antigravity.google/docs/getting-started?tab=cli)
- For `Authentication required`, have the user sign in under the same OS account that runs Unreal. An interactive `agy` session or a separate `agy acp --login` run can cache credentials for ACP. Keep secrets out of Unreal's command and arguments fields, which can appear in editor logs. [Google authentication for ACP](https://antigravity.google/docs/ide/extensions/acp/#authentication)

## Configure the editor

Open **Edit > Editor Preferences > General > Unreal Assistant > External Agent** in the intended project. Enter these settings and open **Window > Unreal Assistant**. Select **Custom** in the panel. The user can accept Unreal's first-launch **Allow** prompt for the configured command.

| Setting | Value |
| --- | --- |
| Use External Agent | Enabled |
| External Agent | `Custom` |
| Custom Agent Command | Absolute path to `agy.exe` on Windows or `agy` on macOS/Linux |
| Custom Agent Arguments | `acp` as one array entry |
| Additional argument for Unreal MCP | `--process-per-session` as a separate entry |

Google requires `--process-per-session` for HTTP MCP servers supplied by the editor. Confirm the flag in `agy acp --help` before using it. For editor tools, ensure **Unreal MCP** and the needed toolset plugins are enabled. Unreal Assistant supplies its editor's MCP connection to the agent. See **Editor Preferences > Agentic Workflows > Model Context Protocol** for auto-start, host port, and URL path. [Google ACP flags](https://antigravity.google/docs/ide/extensions/acp/#flags) · [Epic Unreal MCP setup](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor)

### If editor preferences are inaccessible

Prefer the editor UI when available. For a requested configuration change on a build with the matching settings, locate the active project's `Saved/Config/<PlatformEditor>/EditorPerProjectUserSettings.ini`. On Windows the platform directory is `WindowsEditor`. Confirm the target project and settings section before editing. Save and close the editor before an offline edit when possible, since a running editor can retain stale preferences and overwrite them when saving. Preserve unrelated values, file encoding, and line endings. Keep a local backup and verify the changed lines after writing.

On UE 5.9, the saved settings use the following section and repeated argument keys. Replace the example path with the resolved executable. Update the existing section when present and replace prior entries for these keys. Reopen the project to load the settings and handle the normal first-launch approval in the editor.

```ini
[/Script/AIAssistant.AIAssistantContextUser]
bUseExternalAgent=True
ExternalAgent=Custom
CustomAgentCommand=C:/path/to/agy.exe
CustomAgentArguments=acp
CustomAgentArguments=--process-per-session
```

## Verify and troubleshoot

- For a local ACP handshake, optionally run `python scripts/check_acp.py --agy PATH_TO_AGY --http-mcp` from the skill directory. Use Python 3.9 or later. This sends `initialize` and exits without opening an agent session. Omit `--http-mcp` for chat-only configuration. CLI help and handshake results do not prove Google sign-in or Unreal integration.
- If `Custom` is grayed out, read **External Agent Status** and check the absolute executable path, enabled toggle, and separate argument entries. After an offline edit, reopen the project and check that it loaded the saved values. If using PATH lookup on Windows, the running Epic Games Launcher may also need to be reopened after installation.
- To verify chat, select **Custom**, send a simple prompt, and check for a reply. For startup errors, check Unreal's Output Log for `LogAIAssistant` and check the ACP log location documented by Google. [Google ACP troubleshooting](https://antigravity.google/docs/ide/extensions/acp/#troubleshooting)
- To verify editor tools, select a known actor in a loaded level and ask, "Use Unreal MCP to tell me the name of the actor selected in the editor." Confirm the correct name and an actual Unreal tool call in **Required Actions**. If chat works but editor tools are missing, check Unreal MCP startup in `LogModelContextProtocol`, the toolset plugins, and `--process-per-session`, then reconnect or start a new chat. [Epic connection test](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor#test-your-connection)

Report only what was observed. Distinguish the installed CLI, ACP handshake, saved preferences, successful chat, and verified Unreal tool call when those stages have different outcomes.

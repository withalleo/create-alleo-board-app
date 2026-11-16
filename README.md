# Alleo Board App Creator

Create custom widgets for your Alleo board. The `create-alleo-board-app` skill helps you plan, generate, revise, and check a complete app, then import it into Alleo's **Board App** widget.

The result is one importable file containing the generated app. Create interactive activities, games, dashboards, and tools with shared state, board actions, and external API connections where your Alleo deployment supports them.

_(Board apps were previously known as E-Widgets.)_

## Quick start

1. Install the skill from your project's terminal:

    ```bash
    npx skills add withalleo/create-alleo-board-app
    ```

    Choose your coding agent when prompted. This uses the third-party [skills installer](https://github.com/vercel-labs/skills), which requires Node.js 22.20 or later. Add `-g` to install for use across projects.

2. Open your agent and ask:

    ```text
    Use the create-alleo-board-app skill to create a playable space invader game for my board.
    ```

3. Answer any relevant questions and approve the proposed plan. The assistant then generates the complete app file.
4. In Alleo, add a **Board App** widget, open its settings, and use **Import > Upload file**. Review the requested features and confirm the import.

Local file import requires a board owner with **Board app authoring access**. Owners without authoring access can import approved apps from their organization's assets instead. See the user guide below.

You can also upload your generated board app to your organization's assets for others to use. Ask your Alleo administrator for help.

## Downloads and links

- [GitHub repository](https://github.com/withalleo/create-alleo-board-app) - the standalone skill and this guide.
- [Standalone skill ZIP](https://widgets.withalleo.com/com.withalleo/embed-browser/assets/create-alleo-board-app-skill.zip) - contains the complete `create-alleo-board-app/` folder for manual installation or skill upload.
- [Full plugin ZIP](https://widgets.withalleo.com/com.withalleo/embed-browser/assets/alleo-board-app-skills.zip) - the bundle offered by **Download AI skills** in the Board App settings, including host manifests and the skill under `skills/create-alleo-board-app/`.
- [Introduction to board apps](https://meet.withalleo.com/board/shbdwhhhwi7lg7rxks3dtmpf) - the introduction linked from the Board App settings.
- [Board App user help](https://widgets.withalleo.com/com.withalleo/embed-browser/documentation/help.md) - settings, permissions, and board features.


## Installation options

### Install a skill folder manually

Download and extract the standalone skill ZIP, or download the GitHub repository. Find the folder containing `SKILL.md` and copy that entire folder, named `create-alleo-board-app`, into your agent's skills directory. Keep `references/`, `scripts/`, `agents/`, and `assets/` with it.

| Agent | Project installation | Personal installation |
| --- | --- | --- |
| [Claude Code](https://code.claude.com/docs/en/skills) | `.claude/skills/create-alleo-board-app/` | `~/.claude/skills/create-alleo-board-app/` |
| [OpenAI Codex](https://learn.chatgpt.com/docs/build-skills) | `.agents/skills/create-alleo-board-app/` | `~/.agents/skills/create-alleo-board-app/` |
| [GitHub Copilot](https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-cloud-agent/add-skills) | `.github/skills/create-alleo-board-app/` | `~/.copilot/skills/create-alleo-board-app/` |
| [Cursor](https://cursor.com/docs/skills) | `.cursor/skills/create-alleo-board-app/` | `~/.cursor/skills/create-alleo-board-app/` |
| [Gemini CLI](https://geminicli.com/docs/cli/skills/) | `.gemini/skills/create-alleo-board-app/` | `~/.gemini/skills/create-alleo-board-app/` |

Project paths are relative to the project where you use your agent. `~` means your user home directory. For example, a Codex project installation must contain `.agents/skills/create-alleo-board-app/SKILL.md`. Start a new agent session if the skill does not appear. Remote and cloud sessions may require a project installation or your agent's skill synchronization feature.

### Use the full plugin bundle

Extract the full plugin ZIP and use your agent's plugin installation workflow. The extracted root contains `plugin.json`, `.claude-plugin/plugin.json`, `.codex-plugin/plugin.json`, and `gemini-extension.json`; the skill is inside `skills/create-alleo-board-app/`.

See the host documentation for [Claude plugins](https://code.claude.com/docs/en/plugins), [OpenAI plugins](https://developers.openai.com/plugins/build/plugins), or [Gemini extensions](https://geminicli.com/docs/extensions/reference/). You can also install just the bundled skill folder using the table above.

The GitHub repository distributes the standalone skill. Use the full plugin ZIP when you need the host manifests.

### Use another chat assistant

If your assistant supports uploading skills, use the standalone skill ZIP with its skill upload feature. Follow the host's requirements for enabling skills and code execution. You can also use the ready-made ChatGPT assistant linked above.

If your assistant accepts custom instructions and uploaded knowledge files:

1. Paste the body of `SKILL.md` into its instructions, leaving out the YAML frontmatter between the opening `---` lines.
2. Upload all six files from `references/` as knowledge.
3. If the assistant can run Python, also upload `scripts/validate-board-app.py`.
4. Ask it to follow the skill's planning, generation, and verification workflow.

For an agent with file access but no skill loader, ask it to read the complete `SKILL.md` and follow its instructions. The skill includes online fallback URLs for missing references. An assistant must be able to read those documents and return a complete file or a code block you can save.

## User guide

### 1. Describe your app

Explain what people should see and do. Mention whether viewers should share the same state, whether the app should use other board objects, and whether it needs internet data. For example:

- "Create a simple analog clock with hour and minute hands and customizable colors."
- "Create a shared voting app with three choices and a reset action."
- "Create a playable space invader board app with touch controls."
- "Create a weather panel for Washington DC using an external API connection."

You do not need to know the SDK or write code. If hosting matters, tell the assistant whether you use Alleo cloud, an on-premise deployment, or an offline environment.

### 2. Review the plan

The assistant asks relevant questions, explains its assumptions, and presents a plan before generating the app. Check the layout, interactions, shared state, board actions, and any required permissions or external connections. Confirm the plan or request changes.

### 3. Save the complete file

The assistant delivers one file named `<app name>.AlleoBoardApp.txt`. If it returns a code block, save the complete contents as a plain-text file with that extension. Keep the settings comment at the end of the file intact.

The skill asks the assistant to check the complete file and run its bundled validator when Python is available. Static checks do not replace trying the app on an Alleo board.

### 4. Import into Alleo

1. Add a **Board App** widget to your board, or open the app you want to update.
2. Open its settings and select **Import**.
3. Choose **Upload file** for a local `.AlleoBoardApp.txt` file, or **Pick from the assets** for an available board app asset.
4. Review the import dialog. Select any board objects the app may use and a container for new content if requested.
5. Confirm the import and configure any required external connections.
6. Try the app on the board. For a synchronized app, check it from a second participant's session as well.

Uploading local files and importing from other asset locations require a board owner with authoring access. Owners without authoring access see **Pick from organization assets** and can import apps made available there by their organization. Ask your Alleo administrator if you need access or an approved app asset.

Your organization's security restrictions still apply after import. Feature availability depends on your deployment and permissions. The Board App widget is currently in beta.

### 5. Connect board features and services

- **Actions:** use the app's declared outgoing triggers and incoming actions in Alleo action flows. Ask the assistant which triggers and controls it included.
- **Appearance:** use the widget bar's color and font pickers when the app enables them.
- **Board objects:** select the allowed objects during import or in the available settings. Apps refer to these by their position in the whitelist, starting at 1.
- **External services:** enter credentials through **Configure External Connection** in the widget bar. Keep real API keys out of prompts and app files. API access requires the supported backend proxy and appropriate deployment configuration.
- **Shared state:** ask for synchronization when participants should see the same saved state. State held only inside the page can be lost when the app reloads.

### 6. Revise an existing app

Give the assistant the previous complete `.AlleoBoardApp.txt` file and describe the change. For example:

```text
Use the create-alleo-board-app skill to update the attached voting app.
Add a fourth choice and keep the existing app identity.
```

The assistant should preserve the `contentId`, increase the app version, and return a complete replacement file. Approve an updated plan if needed, then import the new file into the existing Board App widget.

When Alleo recognizes an update, applicable appearance, size, board-object selections, content container, and synchronized state can be retained. Review the import dialog's explanation of what will be kept. Save your previous file if you want a copy to return to.

## Validate an app yourself

Python 3 is optional and uses only the standard library. Node.js is optional for additional inline JavaScript syntax checks. Neither is required to import a generated app into Alleo.

Open a terminal in the skill folder containing `SKILL.md`. In the full plugin bundle, this is `skills/create-alleo-board-app/`. Run:

```bash
python scripts/validate-board-app.py "/path/to/My App.AlleoBoardApp.txt"
```

To check an update against its previous version:

```bash
python scripts/validate-board-app.py "/path/to/My App.AlleoBoardApp.txt" --previous "/path/to/Previous App.AlleoBoardApp.txt"
```

Replace the example paths with your files' actual paths. Use `python3` or `py` if that is your Python command.

The validator checks metadata, the settings footer, actions, feature declarations, SDK usage, and backend definitions. With `--previous`, it also checks app identity and version progression. Fix every `ERROR` and review each `WARNING`. Exit code 0 means no errors were found; warnings may remain. Import and try the app in Alleo to verify its runtime behavior.

## Troubleshooting

| Problem | What to check |
| --- | --- |
| The agent cannot find the skill | Check the installation folder and start a new session. The folder must contain `SKILL.md` and all supporting files. |
| The agent cannot read the instructions | Keep the six reference documents with the skill. If online fallback is unavailable, provide the missing documents directly. |
| Upload is rejected | Use the full `.AlleoBoardApp.txt` filename and the Board App's **Import** tab. |
| Local import is missing | You need board ownership and authoring access. Otherwise use an approved app from organization assets. |
| An app is blank or unresponsive | Confirm the import completed, review organization restrictions, and share the complete file and error details with the assistant. |
| Changes are not shared or disappear | Ask the assistant to use synchronized state. Apps can reload when they return on-screen. |
| An external service fails | Check the configured connection, allowed endpoints, backend proxy availability, and any error message. Do not share credentials when asking for help. |
| A feature is unavailable | Check the Board App help and ask your Alleo administrator about deployment restrictions. |

## Included files

Paths below are relative to the skill folder. In the standalone repository and extracted skill folder, `SKILL.md` is at the root. In the full plugin bundle, the skill folder is `skills/create-alleo-board-app/`.

| Path | Purpose |
| --- | --- |
| `SKILL.md` | Agent workflow, activation metadata, and reference links. |
| `references/AI-INSTRUCTIONS.md` | Generation rules, SDK usage, and final checklist. |
| `references/AI-USER-COMMUNICATION.md` | Questions, planning, and confirmation workflow. |
| `references/IMPORT-FOOTER.md` | Import settings format and validation rules. |
| `references/LIBRARY.md` | Alleo Board App SDK manual. |
| `references/BACKEND-PROXY-SAMPLES.md` | External connection examples. |
| `references/help.md` | Board App end-user help. |
| `scripts/validate-board-app.py` | Optional static validator. |
| `agents/openai.yaml` | OpenAI skill presentation metadata. |
| `assets/` | Skill icon and logo. |

## Updates, help, and license

For installations managed by the skills installer, use `npx skills check` to check for updates and `npx skills update create-alleo-board-app` to update this skill. For manual installations, replace the complete skill folder with the updated download.

See the [Board App help](https://widgets.withalleo.com/com.withalleo/embed-browser/documentation/help.md), [supported features](https://widgets.withalleo.com/com.withalleo/embed-browser/documentation/SUPPORTED-FEATURES.md), and [Alleo support](https://support.withalleo.com/hc/en-us) for further assistance.

Copyright (c) 2026 Max Minds, LLC dba Alleo. All rights reserved. The skill is proprietary; see the included `LICENSE` for its permitted use. Board apps you create with it are yours, subject to the terms governing your use of Alleo.

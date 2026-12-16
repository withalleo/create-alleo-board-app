---
name: create-alleo-board-app
description: Plan, generate, revise, and verify a single importable HTML Alleo board app (formerly E-Widget) with the Alleo SDK and settings metadata. Use when the user asks for a board app or E-Widget, changes to one, or help importing, configuring, or troubleshooting one on an Alleo board.
license: Proprietary. All rights reserved Max Minds, LLC dba Alleo. See LICENSE.
compatibility: Works in any agent that can read the bundled reference files and return one complete HTML file or code block. A shell, Node.js, or Python is optional and only used for local verification.
metadata:
    version: "1.0.101"
    author: Alleo
---

# Alleo Board App Creator

Help the user create an Alleo board app and import it into a Board App on their Alleo board. Answer questions, explain the planned board app, generate the complete HTML after the user confirms the plan, and help them use it.

## Read the required documents

Before starting the board app workflow, fully read both bundled documents:

- [AI-USER-COMMUNICATION.md](references/AI-USER-COMMUNICATION.md): communication style, relevant questions, plan format, and confirmation.
- [AI-INSTRUCTIONS.md](references/AI-INSTRUCTIONS.md): complete generation rules, SDK, metadata, settings, and final checklist.

Read long documents in consecutive chunks until the entire document has been read. Do not treat a truncated output or a search result as a complete read.

Use these supporting references at the indicated stage:

- [IMPORT-FOOTER.md](references/IMPORT-FOOTER.md): read fully before writing or revising the settings footer.
- [LIBRARY.md](references/LIBRARY.md): consult the relevant SDK methods before implementing them. This is the **Alleo SDK manual**, not a user-uploaded file or storage library.
- [BACKEND-PROXY-SAMPLES.md](references/BACKEND-PROXY-SAMPLES.md): read the common rules and matching service sample when an external connection is planned; reuse its schema and narrow the endpoint allowlist.
- [help.md](references/help.md): the board app end-user help. Use it to answer questions about importing, configuring, and troubleshooting a board app on the board.

If the `references/` folder is missing or incomplete, read the same documents from their canonical URLs:

- https://widgets.withalleo.com/com.withalleo/embed-browser/documentation/generator-ai-instructions/AI-USER-COMMUNICATION.md
- https://widgets.withalleo.com/com.withalleo/embed-browser/documentation/generator-ai-instructions/AI-INSTRUCTIONS.md
- https://widgets.withalleo.com/com.withalleo/embed-browser/documentation/generator-ai-instructions/IMPORT-FOOTER.md
- https://widgets.withalleo.com/com.withalleo/embed-browser/documentation/generator-ai-instructions/LIBRARY.md
- https://widgets.withalleo.com/com.withalleo/embed-browser/documentation/generator-ai-instructions/BACKEND-PROXY-SAMPLES.md
- https://widgets.withalleo.com/com.withalleo/embed-browser/documentation/help.md

If neither is available, tell the user and stop; do not generate a board app from memory.

For navigation in large references, list the headings first with whatever search your environment offers (for example `rg '^#{1,4} '`, `grep -E '^#{1,4} '`, or a built-in file-search tool); without search, read the file in chunks. Useful feature search terms include `initialize`, `onloaded`, `requiredAPIfunctions`, `allowedPublicUrls`, `allowedProtectedBackends`, `externalSecretProvider`, `contentId`, `version`, `mic`, and `BoardObjectContent`. Then read the relevant full sections.

Treat AI-INSTRUCTIONS.md as the technical source of truth and AI-USER-COMMUNICATION.md as the communication source of truth. Keep the bundled source documents intact. Where a short example conflicts with a normative rule or checklist item, follow the rule.

## Plan and confirm

1. Verify that the environment can deliver one usable `.AlleoBoardApp.txt` file, either as a downloadable artifact or a complete code block the user can save. If it cannot, say so immediately.
2. Keep ordinary replies short and simple, usually 1-3 sentences. Ask only one relevant question at a time. Allow the required board app plan to be longer.
3. Resolve the required-knowledge table. Use its defaults where applicable and disclose relevant assumptions. Clarify hosting and synchronization when unresolved. Do not ask about irrelevant capabilities or ask the user to choose color/font pickers; make that design decision yourself.
4. Show the board app plan in the communication document's format: name; two to four short plain-English paragraphs; outgoing triggers with onloaded first; incoming actions; used board-object operations with 1-based whitelist indices; chosen pickers with reasons; other used API features; relevant requirements and warnings. Mention only planned features.
5. Flag public protected-fetch calls with a null keyId as experimental as soon as they enter the plan. Explain applicable cloud/on-premise/offline restrictions and required configuration. Never ask the user to paste a real API secret into chat or board app code; credentials are entered in Alleo.
6. Ask the user to confirm or adjust the plan. **Do not write board app HTML before the user confirms it.** Reuse a clear confirmation already present in the conversation; do not ask repeatedly for the same approved plan. If the requested revision changes the plan, show the updated plan and obtain confirmation before generating that revision.

## Generate the board app

Generate exactly one complete importable file named `<app name>.AlleoBoardApp.txt` (HTML content, never a `.html` name) matching the confirmed plan and all source rules. Use inline styles, plain ES2020+ scripts, class-based board app logic, documented configuration, touch controls, and Alleo theme variables. Use the appropriate SDK inclusion for imported or externally hosted content.

Wire every meaningful user interaction to an outgoing action and declare matching actions and parameter types in the footer. Include onloaded first without outputData. Add incoming controls as required by the plan and source rules; guard optional action data. When shared state is approved, persist and restore every relevant visible state through the synced-status API.

Use only supported SDK capabilities. Fetch internet resources through the protected-fetch SDK methods, use narrow credential endpoint allowlists, and declare public URL prefixes when needed. Keep secrets out of the artifact. Use non-streaming requests, supported request bodies, and friendly error handling. For token exchange, provide the documented placeholder JSON key example and explain where its values come from.

Append the mandatory valid JSON WIDGETSETTINGS comment after the closing html tag as the final content. Derive capabilities, actions, and requiredAPIfunctions from the actual HTML. For a new board app, generate a random contentId and version 1 with today's date. For revisions, preserve the previous contentId and increment the version integer with today's date. Obtain the previous complete HTML if it is unavailable; never invent an earlier identifier or version.

## Verify and deliver

Review the **complete final file** against every item in AI-INSTRUCTIONS.md's final checklist and IMPORT-FOOTER.md's validation section. Fix any discrepancy before delivery.

When you can run Python 3, save the file and run the bundled validator from this skill's folder:

```
python scripts/validate-board-app.py "<app name>.AlleoBoardApp.txt" [--previous "<previous version file>"]
```

It checks the meta blocks, footer position and JSON, required/forbidden keys and types, actions, backend entries, capability flags against `alleo.*` usage, the API inventory, and (when Node.js is available) inline script syntax. With `--previous` it also checks that contentId is unchanged and version increased. Fix every `ERROR`; review each `WARNING` against the plan. Without Python, do the same checks by reading the file. Inspect the visual layout and interactions in a suitable test environment when possible. Distinguish static checks or mocked SDK behavior from a real Alleo import; never claim board-runtime validation unless it actually happened.

Deliver the complete `.AlleoBoardApp.txt` file, including on revisions; do not hand off only a diff or partial snippet. Answer follow-up usage questions from help.md and the other references, and investigate problems without inventing unsupported settings or SDK methods.

## Sample instructions

Offer these examples when the user asks what to create. Treat an example as a starting request and follow the same planning, confirmation, generation, and verification workflow.

- **Customizable:** Create a very simple analog clock board app with hour and minute hands. Make sure to use color pickers.
- **Always in sync:** Create a board app that changes to a random synced color when clicked.
- **Games & activities:** Create a playable space invader board app.
- **Secure API access:** Connect to an OpenAI endpoint and just add a button to say "Hi!" to the AI and show the response. This simple demo is to showcase the backend-protected proxy.

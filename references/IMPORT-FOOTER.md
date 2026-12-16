# Import Footer - Generating importable Alleo board app files

You are generating a **single importable file** for an **Alleo Board App**. Read every rule in this file before writing the footer. This document describes the **settings footer** that is appended to the HTML; for the rules that govern the HTML body itself, follow [`AI-INSTRUCTIONS.md`](./AI-INSTRUCTIONS.md) (the source of truth) and the SDK manual in [`LIBRARY.md`](./LIBRARY.md).

---

## What an importable file is

New board app files use `.AlleoBoardApp.txt`. The asset picker and local upload also support `.AlleoBoardApp`, `.Alleo-eWidget.txt`, and `.Alleo-eWidget` for existing files. The creator validator accepts `.AlleoBoardApp.txt`, `.AlleoBoardApp`, and `.Alleo-eWidget.txt` without a filename warning. Always deliver new files with `.txt`.

An importable file is **plain text** with two parts, in this exact order:

1. **The HTML content** - exactly the single self-contained HTML document you generated following `AI-INSTRUCTIONS.md`.
2. **The settings footer** - a single HTML comment, placed at the very end of the file, that carries the board app configuration as JSON.

When the user imports the file, Alleo:

- splits the text at the settings footer,
- stores everything **before** the footer as the board app's `htmlContent` and forces `sourceType` to `Html`,
- parses the JSON inside the footer and applies the whitelisted settings.

The file name **must** end with `.AlleoBoardApp.txt`. The content is HTML, but never deliver it as `.html`: `.html` uploads can be rejected, and the asset picker also recognizes existing-file suffixes. Do not use a bare custom extension for new deliveries.

---

## Exact footer format

Append the footer at the **very end** of the file, after the closing `</html>`.

> **The footer is mandatory and so is every key in it.** Unlike older guidance, the footer is **not** optional decoration, and you may **not** cherry-pick keys. Every board app you generate **must** emit the footer with the **complete set of required keys** below - present, explicitly set, every time. When a feature is not used by the board app, still include its key and set it to its "off" value (`false`, `[]`, or the documented empty/default value). Never omit a required key to "fall back to a default".

### Required keys - always present in every footer

These keys **must appear in every generated footer**, with explicit values:

| Key                                  | "Off" / empty value when unused                                                    |
| ------------------------------------ | ---------------------------------------------------------------------------------- |
| `iframeAllowScripts`                 | `true` (keep `true` - every board app runs JS)                                     |
| `iframeAllowForms`                   | `false`                                                                            |
| `iframeAllowOrientationLock`         | `false`                                                                            |
| `iframeAllowPointerLock`             | `false`                                                                            |
| `iframeDisableUserActions`           | `false`                                                                            |
| `iframeDisableScrolling`             | `false`                                                                            |
| `iframeReferrerPolicy`               | `"no-referrer"`                                                                    |
| `iframeUnloadWhenOffScreen`          | `true`                                                                             |
| `enableIframeCommunication`          | `false`                                                                            |
| `enableGetParams`                    | `false`                                                                            |
| `enableGetUser`                      | `false`                                                                            |
| `enableIframeFuncAddContent`         | `false`                                                                            |
| `enableSyncedStatus`                 | `false`                                                                            |
| `enableActionFlowState`              | `false`                                                                            |
| `enableIframeFuncBoardObjectContent` | `false`                                                                            |
| `enableBackendProxy`                 | `false`                                                                            |
| `incomingActions`                    | `[]`                                                                               |
| `outgoingActions`                    | `[]`                                                                               |
| `backgroundColor`                    | `"#051825"` (reference background; customize only if the user asks)                |
| `textColor`                          | `"#f9fff6"` (reference text color; customize only if the user asks)                |
| `primaryColor`                       | `"#6da8ff"` (reference primary; customize only if the user asks)                   |
| `font`                               | `""` (keeps the Alleo default font)                                                |
| `enabledColorPickers`                | `{ "background": false, "primary": false, "text": false, "font": false }`          |
| `iframeAllowMicrophone`              | `false`                                                                            |
| `version`                            | `"1.<YYYYMMDD>"` (today's date; bump the number and refresh the date on each edit) |
| `contentId`                          | a new random id for a new board app; the **unchanged** id of the earlier version   |
| `requiredAPIfunctions`               | `[]`                                                                               |
| `DefaultWidth`                       | the fixed design width (default `1280`)                                            |
| `DefaultHeight`                      | the fixed design height (default `720`)                                            |

> **Colors are never "off" values.** `backgroundColor`, `textColor`, and `primaryColor` always carry the reference palette (`#051825`, `#f9fff6`, `#6da8ff`) unless the user explicitly asked for customized colors. When modifying an existing board app, **keep its existing color values unchanged** unless the user asks for a color change. Never leave them as `""` or `"transparent"` by default.

Use this canonical shape as the starting point and turn on only the flags the board app actually needs (see _Make the settings match the generated HTML_ below):

```html
<!--
WIDGETSETTINGS:
{
    "iframeAllowScripts": true,
    "iframeAllowForms": false,
    "iframeAllowOrientationLock": false,
    "iframeAllowPointerLock": false,
    "iframeDisableUserActions": false,
    "iframeDisableScrolling": false,
    "iframeReferrerPolicy": "no-referrer",
    "iframeUnloadWhenOffScreen": true,
    "enableIframeCommunication": true,
    "enableGetParams": false,
    "enableGetUser": false,
    "enableIframeFuncAddContent": false,
    "enableSyncedStatus": false,
    "enableActionFlowState": false,
    "enableIframeFuncBoardObjectContent": false,
    "enableBackendProxy": false,
    "incomingActions": [],
    "outgoingActions": [],
    "backgroundColor": "#051825",
    "textColor": "#f9fff6",
    "primaryColor": "#6da8ff",
    "font": "",
    "enabledColorPickers": { "background": false, "primary": false, "text": false, "font": false },
    "iframeAllowMicrophone": false,
    "requiredAPIfunctions": ["initialize"],
    "version": "1.20260625",
    "contentId": "3f6c2a9e-7b41-4d2e-9a58-1c0e5b7d8f20",
    "DefaultWidth": 1280,
    "DefaultHeight": 720
}
-->
```

Hard requirements - the import parser will silently reject the file (or ignore the footer) if any are violated:

- The footer **must be the last thing in the file.** Nothing but optional trailing whitespace may follow the closing `-->`.
- The comment **must** contain the literal token `WIDGETSETTINGS:` immediately before the JSON. Whitespace/newlines around it are fine.
- The content between `WIDGETSETTINGS:` and `-->` **must be a single valid JSON object** (`{ ... }`). It is parsed with `JSON.parse`; trailing commas, comments, single quotes, or `undefined` will make parsing fail and the whole import is rejected.
- The JSON **must not** contain the sequence `-->` anywhere inside string values, or the comment terminates early. Avoid embedding raw HTML comments in any string setting.
- Only include keys from the **allowed settings list** below. Any other key is silently ignored on import, so it has no effect. Do **not** add `htmlContent`, `sourceType`, `url`, `fileId`, `overwriteTextColor` (a legacy key that no longer exists), `boardObjectWhitelist`, or `newContentContainer`; those are derived automatically, unsupported, or chosen by the user in the import dialog.
- **Every key in the "Required keys" table above is mandatory** - include all of them in every footer, with an explicit value. Set unused features to their "off" value (`false` / `[]` / empty), never omit them. Keys not in that table (`allowedProtectedBackends`, `allowedPublicUrls`) remain optional and are added only when relevant.
- **Never put `boardObjectWhitelist` or `newContentContainer` in the footer.** They reference board object ids you cannot know, are not importable, and are chosen by the user in the import dialog instead.
- `DefaultWidth` and `DefaultHeight` **must be supplied together** as positive numbers; on import they set the board app's pixel size via `setSize`. Use the fixed design size you built for (default `1280`×`720`; another size only when the content's natural shape needs it). It is only the initial size - the layout must still adapt when the user resizes the board app.

Separate the HTML and the footer with a blank line for readability (the parser trims trailing whitespace from the HTML automatically).

---

## Allowed settings

Only the following keys may appear in the footer JSON. Use the exact key names, casing, and value types shown. Anything else aborts the import.

### Board features & SDK

| Key                                  | Type      | Default | Meaning                                                                                                                                                                                                                                                                                                                                                                                                                       |
| ------------------------------------ | --------- | ------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `enableIframeCommunication`          | `boolean` | `false` | Master switch for the Alleo SDK bridge. **Must be `true`** if the HTML uses `alleo.*` (actions, synced status, add content, board object content, mic).                                                                                                                                                                                                                                                                       |
| `enableIframeFuncAddContent`         | `boolean` | `false` | Allows `alleo.addContent(...)`. Requires `enableIframeCommunication: true`. The target container (`newContentContainer`) is **not** a footer key - the user picks it in the import dialog.                                                                                                                                                                                                                                    |
| `enableSyncedStatus`                 | `boolean` | `false` | Allows `alleo.setSyncedStatus` / `requestSyncedStatus` / `onSyncedStatusUpdate`. Requires `enableIframeCommunication: true`.                                                                                                                                                                                                                                                                                                  |
| `enableActionFlowState`              | `boolean` | `false` | Allows `alleo.defineStatusValues` (and the `statusValues` option of `alleo.initialize`) to expose values other board objects can read in action flows. Requires `enableIframeCommunication: true`.                                                                                                                                                                                                                            |
| `enableIframeFuncBoardObjectContent` | `boolean` | `false` | Allows reading/writing whitelisted board objects. Requires `enableIframeCommunication: true`. The whitelist itself (`boardObjectWhitelist`) is **not** a footer key - the user fills it in the import dialog, and the HTML's 1-based indices refer to that list.                                                                                                                                                              |
| `iframeAllowMicrophone`              | `boolean` | `false` | Enables the `alleo.mic` bridge. Requires `enableIframeCommunication: true`.                                                                                                                                                                                                                                                                                                                                                   |
| `enableGetParams`                    | `boolean` | `false` | Exposes `alleo.getParams` - the parent page's URL query parameters prefixed with `__embed__` (prefix stripped from the keys). Requires `enableIframeCommunication: true`; set `true` if the HTML reads `alleo.getParams`.                                                                                                                                                                                                     |
| `enableGetUser`                      | `boolean` | `false` | Exposes `alleo.user` - the profile of the currently logged-in board user (name, email, organization, etc.). Requires `enableIframeCommunication: true`; set `true` if the HTML reads `alleo.user`.                                                                                                                                                                                                                            |
| `enableBackendProxy`                 | `boolean` | `false` | Master switch for `alleo.fetchProtectedUrlJSON` / `fetchProtectedUrlText` / `fetchProtectedUrlBinary` and `alleo.openProtectedWebSocket`. **Must be `true`** if the HTML calls any of them for any reason - including a public/unauthenticated fetch with `keyId: null`, not just authenticated calls. Requires `enableIframeCommunication: true`. See [Protected backend connections](#protected-backend-connections) below. |

### Required API functions

| Key                    | Type       | Default | Meaning                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| ---------------------- | ---------- | ------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `requiredAPIfunctions` | `string[]` | `[]`    | Every `alleo.*` endpoint the HTML actually uses, listed **without** the `alleo.` prefix - this includes function calls **and** property reads like `alleo.getParams`/`alleo.user`, not just functions (e.g. `["initialize", "triggerAction", "onIncomingAction", "fetchProtectedUrlJSON", "getParams", "user", "defineStatusValues"]`). List each name once even if used multiple times. Keep it in sync with the HTML whenever a reference is added or removed. |

### Protected backend connections

Use this feature whenever the generated HTML needs to fetch anything from the internet - it's the **only** supported way to do this, whether the request is public/unauthenticated (`keyId: null`) or requires an **API key, bearer token, or any other credential** (a real `keyId`). See [`LIBRARY.md`](./LIBRARY.md#fetchprotectedurljson--fetchprotectedurltext--fetchprotectedurlbinary) for the full `alleo.fetchProtectedUrlJSON` / `fetchProtectedUrlText` / `fetchProtectedUrlBinary` reference, and [`openProtectedWebSocket`](./LIBRARY.md#openprotectedwebsocket) for live WebSocket connections to services that need a key. Always prefer this over a plain `fetch()`, and never:

- hard-code an API key/secret anywhere in the generated HTML/JS (it would be visible to anyone who opens the board app's settings or views the page source),
- ask the user to paste a secret into a `<script>` variable,
- or pass a secret through the `keyId: null` (public) path - it cannot carry credentials.

| Key                        | Type                                                                                                                                                                       | Default | Meaning                                                                                                                                                                                                                                                                                                                                                                                                                                                              |
| -------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `allowedProtectedBackends` | `Record<string, { backendSchemas: [{ method: "QueryParam" \| "Header", template: string, connection: "Http" \| "WebSocket", allowedUrls: [string, ...string[]] }, ...] }>` | `{}`    | One entry per non-null `keyId` used in `alleo.fetchProtectedUrl*(keyId, url, init)` or `alleo.openProtectedWebSocket(keyId, url)`. Not needed for calls that pass `keyId: null` (public content fetch). Declares **which endpoints** that `keyId` may call - it never carries the actual secret value (see below).                                                                                                                                                   |
| `allowedPublicUrls`        | `string[]`                                                                                                                                                                 | `[]`    | **Required whenever the HTML calls `alleo.fetchProtectedUrl*(null, url, init)`** (public/unauthenticated content fetch). List the common URL prefix for each distinct origin/domain the HTML fetches from this way - **not** every individual URL, just one shared prefix per source (e.g. `"https://api.example.com/"` covers every path under it). Group multiple calls to the same domain into a single prefix entry instead of listing each full URL separately. |

`backendSchemas` is a list of one or more schemas that the same credential may be used with (e.g. the same key attached as a header for the REST endpoint and as a query parameter for a streaming endpoint). Each schema has these fields, all **required**:

| Field         | Type                               | Meaning                                                                                                                                                                                                                                                                                                                                      |
| ------------- | ---------------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `method`      | `"QueryParam"` \| `"Header"`       | Where the parent widget injects the credential into the request: as a query string parameter, or as a request header.                                                                                                                                                                                                                        |
| `template`    | `string`                           | The exact header/query-param assignment, using `{{secret.token}}` as the placeholder for the real credential. Format is `"<Name>={{secret.token}}"`, e.g. `"Authorization=Bearer {{secret.token}}"` or `"appid={{secret.token}}"`.                                                                                                           |
| `connection`  | `"Http"` \| `"WebSocket"`          | Use `"Http"` for the URLs called with `fetchProtectedUrl*` (the vast majority of cases). Use `"WebSocket"` for the `wss://` URLs opened with `openProtectedWebSocket`; a `wss://` URL can only be opened when it is listed in a `"WebSocket"` schema. A connection that needs both adds one schema of each kind.                             |
| `allowedUrls` | `[string, ...string[]]` (1+ items) | **The exact URL(s) this `keyId` is permitted to call.** This is a hard security boundary enforced by the platform - a call to any URL not in this list is rejected before the credential is ever attached, no matter what the HTML requests. With several schemas, the union of all their `allowedUrls` forms the boundary for that `keyId`. |

> ⚠️ **`allowedUrls` is mandatory and must be exact/narrow - this is not optional decoration.** List every specific endpoint the generated HTML actually calls (e.g. `"https://api.example.com/v1/forecast"`), not a wildcard or a bare domain you don't fully trust with every path under it. If a `keyId` ends up with no allowed endpoint at all, every request made with it is blocked, so the board app simply will not work. Making it overly broad defeats the entire purpose of the protected-backend feature and will be rejected or flagged during review.

> ⚠️ **`allowedPublicUrls` is required whenever any `fetchProtectedUrl*` call passes `keyId: null`.** Unlike `allowedUrls`, this is not a security allowlist - it just documents where the board app's public data comes from. List one common URL prefix per distinct domain the HTML fetches publicly (e.g. `"https://api.example.com/"`), not every exact URL called on that domain.

Example - a board app that only needs public, unauthenticated fetches (`keyId: null`):

```jsonc
{
    // ...other required keys...
    "enableIframeCommunication": true,
    "enableBackendProxy": true,
    "allowedPublicUrls": ["https://api.example.com/"],
}
```

Matching HTML call:

```js
const data = await alleo.fetchProtectedUrlJSON(null, 'https://api.example.com/data?id=42')
```

Example - a board app that calls one authenticated weather endpoint under the `keyId` `"weatherApi"`:

```jsonc
{
    // ...other required keys...
    "enableIframeCommunication": true,
    "enableBackendProxy": true,
    "allowedProtectedBackends": {
        "weatherApi": {
            "backendSchemas": [
                {
                    "method": "QueryParam",
                    "template": "appid={{secret.token}}",
                    "connection": "Http",
                    "allowedUrls": ["https://api.openweathermap.org/data/2.5/weather"],
                },
            ],
        },
    },
}
```

Matching HTML call:

```js
const data = await alleo.fetchProtectedUrlJSON('weatherApi', 'https://api.openweathermap.org/data/2.5/weather?q=Berlin')
```

Example - OpenAI Chat Completions with a bearer token under `keyId` `"openaiApi"`:

```jsonc
{
    // ...other required keys...
    "enableIframeCommunication": true,
    "enableBackendProxy": true,
    "allowedProtectedBackends": {
        "openaiApi": {
            "backendSchemas": [
                {
                    "method": "Header",
                    "template": "Authorization=Bearer {{secret.token}}",
                    "connection": "Http",
                    "allowedUrls": ["https://api.openai.com/v1/chat/completions"],
                },
            ],
        },
    },
}
```

Matching HTML call:

```js
const completion = await alleo.fetchProtectedUrlJSON('openaiApi', 'https://api.openai.com/v1/chat/completions', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        model: 'gpt-4.1-mini',
        messages: [{ role: 'user', content: 'Write a short summary' }],
    }),
})
```

**The footer never contains the actual API key/token.** Right after the import, Alleo asks the board owner to enter the credential for every declared connection that doesn't have one yet. It can also be entered or changed later from the board app's context menu, via the auto-added **"Configure External Connection `<keyId>`"** action. Until a credential is stored, every `fetchProtectedUrl*(keyId, …)` call fails, and every `openProtectedWebSocket(keyId, …)` connection is refused (close code `1008`).

> Older footers that use a single `backendSchema` object instead of the `backendSchemas` array are still imported correctly; they are converted to the array form, and exports always use `backendSchemas`.

### Actions

| Key               | Type                    | Default | Meaning                                                              |
| ----------------- | ----------------------- | ------- | -------------------------------------------------------------------- |
| `outgoingActions` | `StoredActionTrigger[]` | `[]`    | Actions the board app fires via `alleo.triggerAction('<id>', data)`. |
| `incomingActions` | `StoredActionTrigger[]` | `[]`    | Actions the board app handles via `alleo.onIncomingAction(...)`.     |

`StoredActionTrigger` shape:

```jsonc
{
    "id": "item-selected", // string, required. Matches the id used in the HTML. Pattern: ^[a-zA-Z0-9_-]+$
    "label": "Item selected", // string, required. Human-readable name shown in the board UI.
    "outputData": [
        // only for outgoingActions. Optional. Omit if the action carries no data.
        {
            "id": "value", // string, required. Pattern: ^[a-zA-Z0-9_-]+$. This is the key in the data object.
            "label": "Value", // string, required.
            "type": "Text", // one of: "Text" | "Number" | "Boolean" | "Numbers" | "AnyArray" | "Any"
        },
    ],
    "inputData": [/* same shape */], // only for incomingActions. Optional.
}
```

Rules for actions:

- Use `outputData` **only** inside `outgoingActions`, and `inputData` **only** inside `incomingActions`.
- The parameter `type` value is the action socket data type, given as the exact (case-sensitive) enum name: `"Text"`, `"Number"`, `"Boolean"`, `"Numbers"` (number array), `"AnyArray"` (any array), or `"Any"` (avoid unless necessary).
- **Always declare the mandatory `onloaded` action here**: add `{ "id": "onloaded", "label": "Loaded" }` to `outgoingActions` (no `outputData`). The board only accepts an `alleo.triggerAction(actionId, …)` call whose `actionId` is listed in `outgoingActions`, and `onloaded` is no exception - omitting it means the board app's `onloaded` signal is silently dropped.
- Each data slot `id` is the exact key the HTML reads/writes in the action `data` object - keep them identical.

### Display & appearance / colors & fonts

| Key                         | Type                                           | Default         | Meaning                                                                                                                                                                                                                                                 |
| --------------------------- | ---------------------------------------------- | --------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `iframeUnloadWhenOffScreen` | `boolean`                                      | `true`          | Unload the iframe when scrolled off-screen. Keep `true` unless the board app must keep running while off-screen.                                                                                                                                        |
| `iframeDisableUserActions`  | `boolean`                                      | `false`         | Set `true` when the user cannot interact with the content using a pointer (click/tap/drag/hover) - i.e. display-only content. The built-in color/font pickers don't count toward this - having only those doesn't make a board app pointer-interactive. |
| `iframeDisableScrolling`    | `boolean`                                      | `false`         | Prevent scrolling inside the iframe.                                                                                                                                                                                                                    |
| `backgroundColor`           | `string`                                       | `"transparent"` | Applied as `--alleo-background-color` (e.g. `"#051825"`, `"transparent"`).                                                                                                                                                                              |
| `textColor`                 | `string`                                       | theme           | Applied as `--alleo-text-color` (e.g. `"#f9fff6"`).                                                                                                                                                                                                     |
| `primaryColor`              | `string`                                       | theme           | Applied as `--alleo-primary-color` (e.g. `"#6da8ff"`).                                                                                                                                                                                                  |
| `font`                      | `string`                                       | `""`            | Applied as `--alleo-font`. Leave `""` to keep the Alleo default font stack.                                                                                                                                                                             |
| `enabledColorPickers`       | `{ background, primary, text, font: boolean }` | all `false`     | For each key, `true` shows a matching color/font picker in Alleo's own widget settings panel so board editors can override that value independently of the HTML. Decide per board app which of the 4 to enable - see `AI-INSTRUCTIONS.md`.              |

### Sandbox / security

| Key                          | Type          | Default         | Meaning                                                                              |
| ---------------------------- | ------------- | --------------- | ------------------------------------------------------------------------------------ |
| `iframeAllowScripts`         | `boolean`     | `true`          | Allow JavaScript to run. **Must be `true`** for any board app with `<script>`.       |
| `iframeAllowForms`           | `boolean`     | `true`          | Allow HTML form submission.                                                          |
| `iframeAllowOrientationLock` | `boolean`     | `false`         | Allow the content to lock screen orientation.                                        |
| `iframeAllowPointerLock`     | `boolean`     | `false`         | Allow the Pointer Lock API. Note: blocked by org security policy; do not rely on it. |
| `iframeReferrerPolicy`       | `string` enum | `"no-referrer"` | Referrer policy. One of `"no-referrer"`, `"origin"`, `"strict-origin"`.              |

> Some unsafe sandbox flags (same-origin, modals, top navigation, fullscreen, popups, presentation, downloads) exist in the board app but are **not importable** and are stripped by policy. Never put them in the footer.

### Size

| Key             | Type              | Default | Meaning                                                                                                                         |
| --------------- | ----------------- | ------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `DefaultWidth`  | `number` (pixels) | `1280`  | Initial board app width applied via `setSize` on import. Required; must be paired with `DefaultHeight`. Use your design width.  |
| `DefaultHeight` | `number` (pixels) | `720`   | Initial board app height applied via `setSize` on import. Required; must be paired with `DefaultWidth`. Use your design height. |

> `DefaultWidth`/`DefaultHeight` are exported automatically from the board app's current size. When you author a footer by hand, always set them together (both positive numbers) to the fixed size the HTML was designed for. This is only the initial size: the layout must still adapt when the user resizes the board app.

### Version

| Key       | Type     | Default       | Meaning                                                                                                                         |
| --------- | -------- | ------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| `version` | `string` | `"1.<today>"` | **Always required.** Version stamp in the form `<version>.YYYYMMDD`. Displayed in the board app's settings dialog after import. |

> The `version` value has two parts joined by a dot. `<version>` is an integer that **starts at `1`** for a new board app and is **incremented by one every time the board app is modified** (`1` → `2` → `3`). `YYYYMMDD` is the **date of the most recent change** - update it to today's date every time you modify the board app, not just when it's first created. Example: a board app first created on 25 June 2026 ships as `"1.20260625"`; after two edits three days later it becomes `"3.20260628"`. If no prior version exists, treat the edit as version `1` and use today's date.

### Content id

| Key         | Type     | Default | Meaning                                                                                                                            |
| ----------- | -------- | ------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| `contentId` | `string` | -       | **Always required.** Stable id of the board app across all of its versions. 8-64 characters from `A-Z`, `a-z`, `0-9`, `_` and `-`. |

> Generate a **new random id** (e.g. a UUID such as `"3f6c2a9e-7b41-4d2e-9a58-1c0e5b7d8f20"`) only for a brand-new board app. When you modify an existing board app, **copy its `contentId` from the earlier version unchanged** - never regenerate it, even when `version` changes. When a file with the same `contentId` is imported into a board app that already has it, the import is treated as an **update**: the whitelisted board objects, the container for new content, the colors and font, the synchronized state, and the board app size are kept. A different or missing `contentId` is treated as a different board app and every setting is reset. An invalid value is ignored.

---

## Make the settings match the generated HTML

The footer is not decoration - it must reflect what the HTML code actually does. Before writing it, scan your generated HTML and set the flags accordingly:

1. **Scripts:** if the HTML has any `<script>`, set `iframeAllowScripts: true` (it is the default, but be explicit when the board app depends on JS).
2. **SDK usage:** if the HTML references `alleo.` anywhere (including `<EWidgetSDK />`), set `enableIframeCommunication: true`. Without it, every `alleo.*` call is a no-op.
3. **Actions:** for every `alleo.triggerAction('<id>', { <param>: ... })` in the HTML, add a matching entry to `outgoingActions` with the same `id` and one `outputData` slot per `data` key (matching `id` and a sensible `type`) - **including `onloaded`**, which needs its own `{ "id": "onloaded", "label": "Loaded" }` entry with no `outputData`. For every action id handled in `alleo.onIncomingAction`, add a matching `incomingActions` entry, with `inputData` slots for each expected `data` key. **The footer's action ids and parameter ids must be identical to the strings used in the HTML.**
4. **Synced status:** if the HTML calls `alleo.setSyncedStatus` / `requestSyncedStatus` / `onSyncedStatusUpdate`, set `enableSyncedStatus: true`.
5. **Action flow state:** if the HTML calls `alleo.defineStatusValues` (or passes `statusValues` to `alleo.initialize`), set `enableActionFlowState: true`.
6. **Add content:** if the HTML calls `alleo.addContent`, set `enableIframeFuncAddContent: true`.
7. **Board object content:** if the HTML calls `alleo.getBoardObjectContent` / `replaceBoardObjectContent` / `appendBoardObjectContent`, set `enableIframeFuncBoardObjectContent: true`. Do **not** add `boardObjectWhitelist` to the footer (it is not importable) - tell the user to pick the objects in the import dialog, in the order the HTML's 1-based indices expect.
8. **Microphone:** if the HTML uses `alleo.mic`, set `iframeAllowMicrophone: true` (and `enableIframeCommunication: true`).
9. **Forms:** if the HTML submits a `<form>`, keep `iframeAllowForms: true`.
10. **URL parameters:** if the HTML reads `alleo.getParams`, set `enableGetParams: true`. If the HTML reads `alleo.user`, set `enableGetUser: true`.
11. **Internet fetches:** if the HTML calls `alleo.fetchProtectedUrlJSON` / `fetchProtectedUrlText` / `fetchProtectedUrlBinary` for any reason - public (`keyId: null`) or authenticated - set `enableBackendProxy: true`. For each non-null `keyId` used, also add an `allowedProtectedBackends` entry with `allowedUrls` listing the exact endpoint (s) that `keyId` calls (see [Protected backend connections](#protected-backend-connections)). For every `keyId: null` call, also add the domain's common URL prefix to `allowedPublicUrls` (one prefix per distinct domain, not every exact URL). Never embed the credential itself anywhere in the footer or HTML. If the HTML calls `alleo.openProtectedWebSocket(keyId, url)`, also set `enableBackendProxy: true` and give that `keyId` a `backendSchemas` item with `"connection": "WebSocket"` whose `allowedUrls` lists the exact `wss://` URL (s) (the CORS proxy and `allowedPublicUrls` never apply to WebSockets).
12. **Appearance:** set `backgroundColor`/`primaryColor`/`textColor` to the reference palette (`#051825`/`#6da8ff`/`#f9fff6`) unless the user asked for customized colors, and mirror the `font` you used (each applied as the matching `--alleo-*` CSS variable) so the iframe frame matches the content.
13. **Color/font pickers:** set `enabledColorPickers` to the background/primary/text/font pickers you decided to expose in Alleo's own settings panel - this is a decision you make while designing the board app (see `AI-INSTRUCTIONS.md`), not something mechanically derived from the HTML.
14. **Size:** set `DefaultWidth`/`DefaultHeight` to the fixed pixel size you designed for (both positive numbers, default `1280`×`720`).
15. **Version:** set `version` to `<version>.YYYYMMDD` - start `<version>` at `1` for a new board app and increment it on every modification; set `YYYYMMDD` to today's date every time you modify the board app (it tracks the most recent change, not the original creation date).
16. **Required API functions:** collect every distinct `alleo.*` reference found anywhere in the HTML (from steps 2–11 above and any others, e.g. `alleo.initialize`) into `requiredAPIfunctions`, listing each name once, without the `alleo.` prefix. This includes property reads such as `alleo.getParams` and `alleo.user`, not just function calls.
17. **Content id:** set `contentId` to a new random id for a new board app; when modifying an existing board app, keep the `contentId` of the earlier version unchanged.

If a capability is **not** used by the HTML, **still include its key** in the footer and set it to its "off" value (`false` / `[]` / empty) - see the _Required keys_ table. Do not omit it, and do not enable permissions the board app does not need.

---

## Validate before finishing

- [ ] The footer is the **last** content in the file, after `</html>`.
- [ ] The footer is a single `<!-- ... -->` comment containing the literal `WIDGETSETTINGS:` token.
- [ ] The JSON parses with `JSON.parse` - double-quoted keys/strings, no trailing commas, no comments, no `undefined`.
- [ ] No `-->` appears inside any JSON string value.
- [ ] Only allowed keys are present; no `htmlContent`, `sourceType`, `url`, `fileId`, `overwriteTextColor`, `boardObjectWhitelist`, or `newContentContainer`.
- [ ] `DefaultWidth` and `DefaultHeight` are supplied together as positive numbers matching the design size.
- [ ] **All required keys are present** (the full _Required keys_ table), each with an explicit value; unused features set to `false` / `[]` / empty rather than omitted.
- [ ] `backgroundColor`, `textColor`, and `primaryColor` exactly match the reference palette (`#051825`, `#f9fff6`, `#6da8ff`) unless the user asked for customized colors or an existing board app's colors are being preserved; `font` mirrors the font used; and `enabledColorPickers` matches the color/font picker decision made while designing the board app.
- [ ] The file name ends with `.AlleoBoardApp.txt`, never `.html`.
- [ ] `version` is present in the form `<version>.YYYYMMDD` - number starts at `1` and is incremented on every modification; `YYYYMMDD` is refreshed to today's date on every modification.
- [ ] `contentId` is present - a new random id for a new board app, or the unchanged id of the earlier version when modifying one.
- [ ] `enableIframeCommunication` is `true` whenever the HTML uses `alleo.*`.
- [ ] Every `outgoingActions` / `incomingActions` `id` and parameter `id` exactly matches the HTML.
- [ ] Each feature flag (`enableSyncedStatus`, `enableActionFlowState`, `enableIframeFuncAddContent`, `enableIframeFuncBoardObjectContent`, `iframeAllowMicrophone`, `enableGetParams`, `enableGetUser`) is `true` only when the HTML actually uses that feature, and `false` otherwise.
- [ ] `onloaded` **is** added to `outgoingActions` (`{ "id": "onloaded", "label": "Loaded" }`, no `outputData`).
- [ ] `requiredAPIfunctions` lists every `alleo.*` endpoint actually used in the HTML (without the `alleo.` prefix) - including property reads like `getParams`/`user`, not just function calls - with no unused entries.

---

## Complete example

A button board app that fires `submit` (with a `label` string) and accepts an incoming `reset`, synchronizing its state. Only the footer is shown here; the HTML above it follows `AI-INSTRUCTIONS.md`.

```html
<!doctype html>
<html lang="en">
    <!-- ... full self-contained widget HTML per AI-INSTRUCTIONS.md ... -->
</html>

<!--
WIDGETSETTINGS:
{
    "iframeAllowScripts": true,
    "iframeAllowForms": false,
    "iframeAllowOrientationLock": false,
    "iframeAllowPointerLock": false,
    "iframeDisableUserActions": false,
    "iframeDisableScrolling": false,
    "iframeReferrerPolicy": "no-referrer",
    "iframeUnloadWhenOffScreen": true,
    "enableIframeCommunication": true,
    "enableGetParams": false,
    "enableGetUser": false,
    "enableIframeFuncAddContent": false,
    "enableSyncedStatus": true,
    "enableActionFlowState": false,
    "enableIframeFuncBoardObjectContent": false,
    "enableBackendProxy": false,
    "incomingActions": [
        {
            "id": "reset",
            "label": "Reset"
        }
    ],
    "outgoingActions": [
        {
            "id": "onloaded",
            "label": "Loaded"
        },
        {
            "id": "submit",
            "label": "Submit",
            "outputData": [
                { "id": "label", "label": "Label", "type": "Text" }
            ]
        }
    ],
    "backgroundColor": "#051825",
    "textColor": "#f9fff6",
    "primaryColor": "#6da8ff",
    "font": "",
    "enabledColorPickers": { "background": true, "primary": true, "text": true, "font": false },
    "iframeAllowMicrophone": false,
    "requiredAPIfunctions": ["initialize", "triggerAction", "setSyncedStatus", "onIncomingAction", "onSyncedStatusUpdate"],
    "version": "1.20260625",
    "contentId": "3f6c2a9e-7b41-4d2e-9a58-1c0e5b7d8f20",
    "DefaultWidth": 1280,
    "DefaultHeight": 720
}
-->
```

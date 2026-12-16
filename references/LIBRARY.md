# Alleo Board App utility library

The Board App rename changes product wording only. Existing board apps keep using the same `@withalleo/ewidget-utils` library, `AlleoEWidget` global, `<EwidgetSDK />` tag, SDK functions, and script URL. Do not rename these identifiers in existing or newly generated app code.

A JavaScript library that can be used within an Alleo board app to provide additional functionalities.

## Insert library

To use the library, you have to insert the `<EWidgetSDK />` tag at the beginning of the `<body>`, before any script that accesses `alleo` (it doesn't have a closing tag). This defines the `alleo` class. Configuration-only scripts in the `<head>` (such as a `settings` object) run before it and must not access `alleo`.

> The short code examples in this document are partial snippets, not complete board apps. The "Full sample" pages follow the board app rules of [AI-INSTRUCTIONS.md](AI-INSTRUCTIONS.md) (configuration section, theme variables, class-based logic with JSDoc, listeners registered before an awaited `initialize()`), but as SDK demos they omit the `WIDGETNAME` / `WIDGETDESCRIPTION` / `WIDGETHELP` header blocks and the `WIDGETSETTINGS` footer that a generated `.AlleoBoardApp.txt` file must contain.

```html
<EWidgetSDK />
<button id="button">Add a notepad</button>
<script>
    document.getElementById('button').onclick = () =>
        alleo.addContent({ type: 'notepad', textFormat: 'markdown', text: '# Status\n\nAll systems go.' })
</script>
```

Alternatively when using an url (not recommended) instead of the `<EWidgetSDK />` tag, you have to link the library directly.

```html
<script src="https://widgets.withalleo.com/com.withalleo/embed-browser/assets/widgetAssets/ewidget-utils.umd.js"></script>
<script>
    const alleo = AlleoEWidget.getEmbedWidgetMessenger({ debug: false })
</script>
```

## Colors & fonts

Every board app is configured with a **background color**, a **text color**, a **primary color**, and a **font**. Once you call [`alleo.initialize()`](#initialize) (or [`alleo.requestColorUpdate()`](#requestcolorupdate)), the library applies them as CSS custom properties on `document.body`:

| CSS variable               | Purpose                                         |
| -------------------------- | ----------------------------------------------- |
| `--alleo-background-color` | The board app's configured background color     |
| `--alleo-text-color`       | The board app's configured text color           |
| `--alleo-primary-color`    | The board app's configured primary/accent color |
| `--alleo-font`             | The board app's configured font stack           |

Define fallback values for all four at the top of your first `<style>` block, so the board app still looks right before Alleo applies the real values (or when running standalone, outside of Alleo). Alleo sets its values as **inline styles** on `document.body`, so they always take priority over your CSS fallback once `initialize()` / `requestColorUpdate()` responds - you don't need `!important` or any special selector.

```css
body {
    --alleo-background-color: #051825;
    --alleo-text-color: #f9fff6;
    --alleo-primary-color: #6da8ff;
    --alleo-font: 'PT Root UI', Roboto, 'Helvetica Neue', 'Ubuntu Sans', Helvetica, Verdana, sans-serif;
}
```

Reference them with `var(--alleo-background-color)`, `var(--alleo-text-color)`, `var(--alleo-primary-color)`, and `var(--alleo-font, sans-serif)`. If you need extra shades (hover states, borders, etc.), derive them from these three colors (e.g. with `color-mix()`) instead of hard-coding unrelated colors.

## Methods

### initialize

`initialize(options?: { timeoutMs?: number; statusValues?: EmbedStatusValueFormat }): Promise<void>`

Call this once, right after the SDK loads, to set up your board app. It replaces manually calling `requestSyncedStatus()` on load: it requests the synced status, the forwarded URL parameters, the current user profile **and** the board app's configured colors/font (applying them as the CSS variables described above).

It returns a promise that resolves once every response has been received. Responses that never arrive - for example, when a feature is disabled in the widget settings - are bounded by `timeoutMs` (default `500` ms), so the promise **always resolves and never rejects**. You can safely `await` it before reading `getParams` or `user`.

**`initialize()` automatically fires the `onloaded` action for you** (after the DOM has settled, right before its promise resolves) - do not call `alleo.triggerAction('onloaded')` yourself. Register all listeners and finish necessary startup work before calling it, because code after the `await` runs after `onloaded` has fired.

```js
await alleo.initialize()
```

Pass `statusValues` to declare the [status values](#definestatusvalues) your content exposes to action flows. They are declared before the `onloaded` action fires, so the board can read them right away. This is the preferred place to declare them:

```js
await alleo.initialize({
    statusValues: {
        score: { label: 'Score', type: 'Number', valueFunction: () => score },
        playerName: { label: 'Player name', type: 'Text', valueFunction: () => playerName },
        finished: { label: 'Finished', type: 'Boolean', valueFunction: () => finished },
    },
})
```

Equivalent to calling both of the following, but preferred for startup:

```js
alleo.requestSyncedStatus()
alleo.requestColorUpdate()
```

Call it once at startup - you don't need to fire `onloaded` manually, `initialize()` does it for you once it completes.

---

### getParams

`getParams: Record<string, string>` _(read-only property)_

The URL parameters forwarded from the page that hosts Alleo. When **Allow access to URL parameters (starting with "\_\_embed\_\_")** is enabled in the board app's **Board features** tab, every query parameter of the parent page whose name starts with `__embed__` is exposed here with the `__embed__` prefix stripped from the key.

The values are captured once, when you call [`alleo.initialize()`](#initialize) (which requests them from the board app), and stay stable for the lifetime of the embed. The property returns an empty object until the parent responds, or when the feature is disabled.

```js
await alleo.initialize()

// Parent page URL: https://host.example.com/board?__embed__userId=42&__embed__lang=en&theme=dark
console.log(alleo.getParams) // { userId: '42', lang: 'en' }  (note: "theme" is not shared)
```

> Because the values arrive asynchronously, `await alleo.initialize()` before reading `getParams`. If you don't await it, read `getParams` once the SDK has had a chance to receive the response (for example inside `alleo.onSyncedStatusUpdate(...)` or after a short delay), not synchronously on the same tick as `initialize()`.

---

### user

`user: EmbedUserProfile` _(read-only property)_

The profile of the currently logged-in board user, forwarded from the board app. When **Allow access to the current user profile** is enabled in the board app's **Board features** tab, this exposes the user's identity:

```ts
interface EmbedUserProfile {
    firstName?: string
    lastName?: string
    displayName?: string
    email?: string
    imageUrl?: string
    organization?: { name?: string; id?: string }
    lastActivityAt?: Date
    lastLoginAt?: Date
    displayColor?: string
}
```

The value is captured once, when you call [`alleo.initialize()`](#initialize) (which requests it from the board app), and stays stable for the lifetime of the embed. The property returns an empty object until the parent responds, or when the feature is disabled.

```js
await alleo.initialize()
console.log(alleo.user) // { firstName: 'Ada', lastName: 'Lovelace', email: 'ada@example.com', organization: { name: 'Alleo' }, ... }
```

> Because the value arrives asynchronously, `await alleo.initialize()` before reading `user`. If you don't await it, read `user` once the SDK has had a chance to receive the response (for example inside `alleo.onSyncedStatusUpdate(...)` or after a short delay), not synchronously on the same tick as `initialize()`.

---

### triggerAction

`triggerAction(actionId: string, data?: Record<string, unknown>): void`

Triggers an object action on the Alleo board with optional parameters.

It is commonly used on user actions within your board app, since you can set up functionalities on your board that reacts to these.

```js
alleo.triggerAction('demo', {
    'demo-param': 'Hello from iframe',
})
```

<details>
<summary>Full sample</summary>

```html
<!doctype html>
<html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Alleo Board App - Basic actions</title>
        <!-- =============== Configuration =============== -->
        <script>
            const settings = {
                /** @type {string} Outgoing action ID fired by the trigger button. */
                actionId: 'demo',
            }
        </script>
        <style>
            body {
                /* Defaults - alleo.initialize() overrides these with the widget's configured theme */
                --alleo-background-color: #051825;
                --alleo-text-color: #f9fff6;
                --alleo-primary-color: #6da8ff;
                --alleo-font: 'PT Root UI', Roboto, 'Helvetica Neue', 'Ubuntu Sans', Helvetica, Verdana, sans-serif;
            }
        </style>
        <!-- ============= END Configuration ============= -->
        <style>
            body {
                margin: 0;
                padding: 16px;
                font-family: var(--alleo-font, sans-serif);
                font-size: 16px;
                background: var(--alleo-background-color);
                color: var(--alleo-text-color);
            }

            button {
                padding: 8px 12px;
                margin: 0 8px 8px 0;
                border: none;
                font: inherit;
                background: color-mix(in srgb, var(--alleo-primary-color) 70%, black);
                color: var(--alleo-text-color);
            }
        </style>
    </head>
    <body>
        <EWidgetSDK />
        <h1>Alleo Board App - Basic actions</h1>
        <p>This page is intended to run inside the Board App iframe. Open the browser console to see the log.</p>

        <button id="trigger">Trigger action</button>
        <button id="request">Request synced status</button>

        <script>
            /**
             * BasicActionsDemo - fires an outgoing action and logs incoming actions and synced status.
             */
            class BasicActionsDemo {
                /**
                 * Registers all listeners before initialization.
                 */
                constructor() {
                    alleo.onSyncedStatusUpdate((status) => console.log('BasicActionsDemo: synced status', status))
                    alleo.onIncomingAction(({ actionId, data }) => console.log(`BasicActionsDemo: incoming action ${actionId}`, data))
                    document.getElementById('trigger').addEventListener('click', () => this.triggerDemoAction())
                    document.getElementById('request').addEventListener('click', () => this.requestStatus())
                }

                /**
                 * Initializes the SDK; initialize() fires `onloaded` automatically.
                 */
                async start() {
                    await alleo.initialize()
                }

                /**
                 * Fires the outgoing demo action.
                 */
                triggerDemoAction() {
                    alleo.triggerAction(settings.actionId, { 'demo-param': 'Hello from iframe' })
                    console.log('BasicActionsDemo.triggerDemoAction: action sent')
                }

                /**
                 * Re-requests the synced status mid-session.
                 */
                requestStatus() {
                    alleo.requestSyncedStatus()
                    console.log('BasicActionsDemo.requestStatus: request sent')
                }
            }

            new BasicActionsDemo().start()
        </script>
    </body>
</html>
```

</details>

---

### addContent

`addContent(params): void`

Adds content to your board.

```js
alleo.addContent({
    type: 'notepad',
    textFormat: 'markdown',
    text: '# Status\n\nAll systems go.',
})
```

#### Parameters

Union of the following shapes:

- `{ type: 'html', html: string }`
- `{ type: 'notepad', text?: string | string[], textFormat?: 'text' | 'markdown' | 'html' }`
- `{ type: 'sticky-note', text?: string, color?: string, outlineColor?: string, shape?: string }`
- `{ type: 'image', url: string }`
- `{ type: 'video', fileId: string }`

<details>
<summary>Full sample</summary>

```html
<!doctype html>
<html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Alleo Board App - Add content</title>
        <!-- =============== Configuration =============== -->
        <script>
            const settings = {
                /** @type {string} Markdown text of the added notepad. */
                notepadText: '# New note\n\nAdded from iframe.',
                /** @type {{ text: string, color: string, outlineColor: string, shape: string }} The added sticky note. */
                stickyNote: { text: 'Remember to review the draft', color: '#FFE680', outlineColor: '#B38F00', shape: 'square' },
                /** @type {string} HTML document of the added HTML embed. */
                embedHtml: '<!doctype html><html><body><h2>Hello from iframe</h2></body></html>',
            }
        </script>
        <style>
            body {
                /* Defaults - alleo.initialize() overrides these with the widget's configured theme */
                --alleo-background-color: #051825;
                --alleo-text-color: #f9fff6;
                --alleo-primary-color: #6da8ff;
                --alleo-font: 'PT Root UI', Roboto, 'Helvetica Neue', 'Ubuntu Sans', Helvetica, Verdana, sans-serif;
            }
        </style>
        <!-- ============= END Configuration ============= -->
        <style>
            body {
                margin: 0;
                padding: 16px;
                font-family: var(--alleo-font, sans-serif);
                font-size: 16px;
                background: var(--alleo-background-color);
                color: var(--alleo-text-color);
            }

            button {
                padding: 8px 12px;
                margin: 0 8px 8px 0;
                border: none;
                font: inherit;
                background: color-mix(in srgb, var(--alleo-primary-color) 70%, black);
                color: var(--alleo-text-color);
            }
        </style>
    </head>
    <body>
        <EWidgetSDK />
        <h1>Alleo Board App - Add content</h1>
        <p>These commands require "Enable adding new content to the board" in settings.</p>

        <button id="add-notepad">Add notepad</button>
        <button id="add-sticky">Add sticky note</button>
        <button id="add-html">Add HTML embed</button>

        <script>
            /**
             * AddContentDemo - adds a notepad, a sticky note, or an HTML embed to the board.
             */
            class AddContentDemo {
                /**
                 * Registers all listeners before initialization.
                 */
                constructor() {
                    document.getElementById('add-notepad').addEventListener('click', () => this.addNotepad())
                    document.getElementById('add-sticky').addEventListener('click', () => this.addStickyNote())
                    document.getElementById('add-html').addEventListener('click', () => this.addHtmlEmbed())
                }

                /**
                 * Initializes the SDK; initialize() fires `onloaded` automatically.
                 */
                async start() {
                    await alleo.initialize()
                }

                /**
                 * Adds a markdown notepad to the board.
                 */
                addNotepad() {
                    alleo.addContent({ type: 'notepad', textFormat: 'markdown', text: settings.notepadText })
                    console.log('AddContentDemo.addNotepad: notepad added')
                }

                /**
                 * Adds a sticky note to the board.
                 */
                addStickyNote() {
                    alleo.addContent({ type: 'sticky-note', ...settings.stickyNote })
                    console.log('AddContentDemo.addStickyNote: sticky note added')
                }

                /**
                 * Adds an HTML embed to the board.
                 */
                addHtmlEmbed() {
                    alleo.addContent({ type: 'html', html: settings.embedHtml })
                    console.log('AddContentDemo.addHtmlEmbed: HTML embed added')
                }
            }

            new AddContentDemo().start()
        </script>
    </body>
</html>
```

</details>

---

### requestSyncedStatus

`requestSyncedStatus(): void`

Requests the current synchronized status of the board app.

After calling, the onSyncedStatusUpdate callback will trigger.

```js
alleo.requestSyncedStatus()
```

> You normally don't need to call this directly on startup - [`alleo.initialize()`](#initialize) calls it for you. Call it directly only if you need to re-sync mid-session.

---

### requestColorUpdate

`requestColorUpdate(): void`

Requests the board app's currently configured colors and font. When the response arrives, the library automatically applies them as the `--alleo-background-color`, `--alleo-text-color`, `--alleo-primary-color`, and `--alleo-font` CSS variables on `document.body` - there's no callback to register, just read the CSS variables in your stylesheet (see [Colors & fonts](#colors--fonts)).

```js
alleo.requestColorUpdate()
```

> You normally don't need to call this directly on startup - [`alleo.initialize()`](#initialize) calls it for you.

---

### setSyncedStatus

`setSyncedStatus(status: Record<string, unknown>): void`

Sets the synchronized status of the board app.

The status is a record (an object). You can set these values individually.

If the value exists, it will be overwritten.

```js
alleo.setSyncedStatus({
    color: '#FFAA33',
})
```

<details>
<summary>Full sample</summary>

```html
<!doctype html>
<html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Alleo Board App - Synced status</title>
        <!-- =============== Configuration =============== -->
        <script>
            const settings = {
                /** @type {string} Label prefix of the counter button. */
                buttonLabel: 'Clicks',
            }
        </script>
        <style>
            body {
                /* Defaults - alleo.initialize() overrides these with the widget's configured theme */
                --alleo-background-color: #051825;
                --alleo-text-color: #f9fff6;
                --alleo-primary-color: #6da8ff;
                --alleo-font: 'PT Root UI', Roboto, 'Helvetica Neue', 'Ubuntu Sans', Helvetica, Verdana, sans-serif;
            }
        </style>
        <!-- ============= END Configuration ============= -->
        <style>
            body {
                margin: 0;
                padding: 16px;
                font-family: var(--alleo-font, sans-serif);
                font-size: 16px;
                background: var(--alleo-background-color);
                color: var(--alleo-text-color);
            }

            button {
                padding: 8px 12px;
                margin: 0 8px 8px 0;
                border: none;
                font: inherit;
                background: color-mix(in srgb, var(--alleo-primary-color) 70%, black);
                color: var(--alleo-text-color);
            }
        </style>
    </head>
    <body>
        <EWidgetSDK />
        <h1>Alleo Board App - Synced status</h1>
        <p>Click the button to increase a counter that is synced to every viewer.</p>

        <button id="counter"></button>

        <script>
            /**
             * SyncedCounterDemo - keeps a click counter in synced status.
             */
            class SyncedCounterDemo {
                /** @type {number} Current click count. */
                count = 0

                /**
                 * Registers all listeners before initialization.
                 * @param {HTMLButtonElement} buttonElement - The counter button.
                 */
                constructor(buttonElement) {
                    /** @type {HTMLButtonElement} The counter button. */
                    this.button = buttonElement
                    this.button.disabled = true
                    this.render()
                    alleo.onSyncedStatusUpdate((status) => this.applyStatus(status))
                    this.button.addEventListener('click', () => this.increment())
                }

                /**
                 * Initializes the SDK; initialize() applies the synced status and fires `onloaded` automatically.
                 */
                async start() {
                    await alleo.initialize()
                    this.button.disabled = false
                }

                /**
                 * Increases the counter and stores it in synced status. Each viewer writes its own count
                 * (last write wins), so simultaneous clicks can overwrite each other and clicks may be lost.
                 */
                increment() {
                    this.count += 1
                    this.render()
                    alleo.setSyncedStatus({ count: this.count })
                    console.log('SyncedCounterDemo.increment: count', this.count)
                }

                /**
                 * Applies a received synced status.
                 * @param {Record<string, unknown>} status - The full synced-status object.
                 */
                applyStatus(status) {
                    if (typeof status?.count !== 'number') return
                    this.count = status.count
                    this.render()
                }

                /**
                 * Shows the current count on the button.
                 */
                render() {
                    this.button.textContent = `${settings.buttonLabel}: ${this.count}`
                }
            }

            new SyncedCounterDemo(document.getElementById('counter')).start()
        </script>
    </body>
</html>
```

</details>

---

### defineStatusValues

`defineStatusValues(values: Record<string, { label?: string; type?: 'Text' | 'Number' | 'Boolean' | 'Numbers' | 'AnyArray' | 'Any'; value?: unknown; valueFunction?: () => unknown | Promise<unknown> }>): void`

Declares the **status values** your content exposes to the board. Other objects can read them in action flows, without your content having to trigger anything. The declaration is a format map of `id → declaration` (the same shape as the old `stateFormat`), where the key is the id of the value:

```js
alleo.defineStatusValues({
    score: { label: 'Score', type: 'Number', valueFunction: () => score },
})
```

| Key             | Meaning                                                                                  |
| --------------- | ---------------------------------------------------------------------------------------- |
| `label`         | Name shown in the action flow editor. Defaults to the id.                                |
| `type`          | `Text`, `Number`, `Boolean`, `Numbers`, `AnyArray` or `Any`. Defaults to `Any`.          |
| `valueFunction` | Returns the current value. Called every time the board reads your state. May be `async`. |
| `value`         | Constant value reported to the board. Used only when no `valueFunction` is given.        |

> **The board pulls, your content never pushes.** Whenever an action flow reads this board app's state, the board app asks your content for fresh values and every `valueFunction` runs again. Keep them fast and side-effect free: they must only _read_ your state, never change it. If they take longer than a second, the board app falls back to the values it received last time.

Each call replaces the complete set of declared values, so pass every value you expose. The declaration is **local to each client** and lost on reload, so your content has to declare it again after every load - preferably through [`alleo.initialize({ statusValues })`](#initialize), so the board sees the values before `onloaded` fires. Use [`setSyncedStatus`](#setsyncedstatus) for data that must be shared between users.

Every call is ignored (with a console warning) unless **Allow content to expose its state** is enabled in the board app's **Board features** tab. At most 32 values can be declared; each returned value is coerced to the declared type, texts are truncated at 4096 characters and arrays at 256 items. Return plain data (strings, numbers, booleans, arrays, plain objects) - anything that cannot cross the iframe boundary, such as a function or a DOM node, is skipped with a console warning.

Partial snippet - in a real board app this code lives inside the board app class:

```js
const alleo = AlleoEWidget.getEmbedWidgetMessenger()

let score = 0
let playerName = ''

await alleo.initialize({
    statusValues: {
        score: { label: 'Score', type: 'Number', valueFunction: () => score },
        playerName: { label: 'Player name', type: 'Text', valueFunction: () => playerName },
        finished: { label: 'Finished', type: 'Boolean', valueFunction: () => score >= 100 },
        highScore: { label: 'High score', type: 'Number', valueFunction: async () => await loadHighScore() },
        level: { label: 'Level', type: 'Text', value: 'beginner' },
    },
})

function setScore(next) {
    score = next // no need to publish anything, the board reads it when it needs it
}
```

---

### onSyncedStatusUpdate

`onSyncedStatusUpdate(handler: (status: Record<string, unknown>) => void): () => void`

Triggers a callback when the synchronized status changes. (ie. `setSyncedStatus` is called on any instance on the board app)

The returned status is always the full status, even if `setSyncedStatus` is called with a partial status.

```js
alleo.onSyncedStatusUpdate((status) => {
    console.log('synced status', status)
})
```

---

### onIncomingAction

`onIncomingAction(handler: (payload: { actionId: string; data: Record<string, unknown> }) => void): () => void`

Triggers a callback when any of the board app's incoming action triggers is triggered.

Note: `data` is optional and might be empty.

```js
alleo.onIncomingAction(({ actionId, data }) => {
    console.log('incoming action', actionId, data)
})
```

---

### getBoardObjectContent

`getBoardObjectContent(index: number, options?: { format?: 'text' | 'html' | 'markdown' }): Promise<string[]>`

Retrieves the text content of a whitelisted board object. The `index` is 1-based and refers to the position of the object in the board app's **Board object whitelist** setting.

Returns a `Promise` that resolves with an array of content strings. The promise rejects if the board app reports an error or if the request times out (30 s).

```js
const content = await alleo.getBoardObjectContent(1, { format: 'text' })
console.log(content.join('\n'))
```

#### Parameters

| Parameter        | Type                             | Default  | Description                                            |
| ---------------- | -------------------------------- | -------- | ------------------------------------------------------ |
| `index`          | `number`                         | -        | 1-based position of the board object in the whitelist. |
| `options.format` | `'text' \| 'html' \| 'markdown'` | `'text'` | The format to retrieve content in.                     |

<details>
<summary>Full sample</summary>

```html
<!doctype html>
<html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Alleo Board App - Board object content</title>
        <!-- =============== Configuration =============== -->
        <script>
            const settings = {
                /** @type {number} 1-based index of the whitelisted board object. */
                objectIndex: 1,
                /** @type {'text' | 'html' | 'markdown'} Content format used for reading and writing. */
                format: 'text',
            }
        </script>
        <style>
            body {
                /* Defaults - alleo.initialize() overrides these with the widget's configured theme */
                --alleo-background-color: #051825;
                --alleo-text-color: #f9fff6;
                --alleo-primary-color: #6da8ff;
                --alleo-font: 'PT Root UI', Roboto, 'Helvetica Neue', 'Ubuntu Sans', Helvetica, Verdana, sans-serif;
            }
        </style>
        <!-- ============= END Configuration ============= -->
        <style>
            body {
                margin: 0;
                padding: 16px;
                font-family: var(--alleo-font, sans-serif);
                font-size: 16px;
                background: var(--alleo-background-color);
                color: var(--alleo-text-color);
            }

            button {
                padding: 8px 12px;
                margin: 0 8px 8px 0;
                border: none;
                font: inherit;
                background: color-mix(in srgb, var(--alleo-primary-color) 70%, black);
                color: var(--alleo-text-color);
            }

            textarea {
                box-sizing: border-box;
                width: 100%;
                min-height: 80px;
                margin-bottom: 8px;
                border: none;
                font: inherit;
                background: color-mix(in srgb, var(--alleo-background-color) 85%, var(--alleo-text-color));
                color: var(--alleo-text-color);
            }
        </style>
    </head>
    <body>
        <EWidgetSDK />
        <h1>Alleo Board App - Board object content</h1>
        <p>
            These commands require <strong>Enable reading/writing board object content</strong>
            and at least one whitelisted board object in settings.
        </p>

        <textarea id="text" placeholder="Enter text to replace or append..."></textarea>

        <button id="get">Get content</button>
        <button id="replace">Replace content</button>
        <button id="append">Append content</button>

        <script>
            /**
             * BoardContentDemo - reads, replaces, and appends the content of a whitelisted board object.
             */
            class BoardContentDemo {
                /**
                 * Registers all listeners before initialization.
                 * @param {HTMLTextAreaElement} textElement - The text area for the content.
                 */
                constructor(textElement) {
                    /** @type {HTMLTextAreaElement} The text area for the content. */
                    this.textElement = textElement
                    alleo.onError(({ index, error, requestId }) =>
                        console.error(`BoardContentDemo: error on object #${index} (requestId=${requestId})`, error),
                    )
                    document.getElementById('get').addEventListener('click', () => this.getContent())
                    document.getElementById('replace').addEventListener('click', () => this.replaceContent())
                    document.getElementById('append').addEventListener('click', () => this.appendContent())
                }

                /**
                 * Initializes the SDK; initialize() fires `onloaded` automatically.
                 */
                async start() {
                    await alleo.initialize()
                }

                /**
                 * Reads the board object content into the text area.
                 */
                async getContent() {
                    console.log('BoardContentDemo.getContent: reading object', settings.objectIndex)
                    try {
                        const content = await alleo.getBoardObjectContent(settings.objectIndex, { format: settings.format })
                        this.textElement.value = content.join('\n')
                    } catch (err) {
                        console.error('BoardContentDemo.getContent: failed', err)
                    }
                }

                /**
                 * Replaces the board object content with the text area value.
                 */
                replaceContent() {
                    alleo.replaceBoardObjectContent(settings.objectIndex, this.textElement.value, { format: settings.format })
                    console.log('BoardContentDemo.replaceContent: replace sent')
                }

                /**
                 * Appends the text area value to the board object content.
                 */
                appendContent() {
                    alleo.appendBoardObjectContent(settings.objectIndex, this.textElement.value, { format: settings.format })
                    console.log('BoardContentDemo.appendContent: append sent')
                }
            }

            new BoardContentDemo(document.getElementById('text')).start()
        </script>
    </body>
</html>
```

</details>

---

### replaceBoardObjectContent

`replaceBoardObjectContent(index: number, text: string | string[], options?: { format?: 'text' | 'html' | 'markdown' }): void`

Replaces the text content of a whitelisted board object. This is a fire-and-forget operation - there is no success response. Errors are reported asynchronously via `onError`.

```js
alleo.replaceBoardObjectContent(1, '# New content', { format: 'markdown' })
```

#### Parameters

| Parameter        | Type                             | Default  | Description                                                |
| ---------------- | -------------------------------- | -------- | ---------------------------------------------------------- |
| `index`          | `number`                         | -        | 1-based position of the board object in the whitelist.     |
| `text`           | `string \| string[]`             | -        | The replacement text. Accepts a single string or an array. |
| `options.format` | `'text' \| 'html' \| 'markdown'` | `'text'` | The format of the provided text.                           |

---

### appendBoardObjectContent

`appendBoardObjectContent(index: number, text: string | string[], options?: { format?: 'text' | 'html' | 'markdown' }): void`

Appends text to the existing content of a whitelisted board object. Identical to `replaceBoardObjectContent` except that the new text is appended instead of replacing the existing content.

```js
alleo.appendBoardObjectContent(1, '\nExtra line')
```

#### Parameters

| Parameter        | Type                             | Default  | Description                                              |
| ---------------- | -------------------------------- | -------- | -------------------------------------------------------- |
| `index`          | `number`                         | -        | 1-based position of the board object in the whitelist.   |
| `text`           | `string \| string[]`             | -        | The text to append. Accepts a single string or an array. |
| `options.format` | `'text' \| 'html' \| 'markdown'` | `'text'` | The format of the provided text.                         |

---

### onError

`onError(handler: (payload: { index: number; error: string; requestId?: string }) => void): () => void`

Registers a callback that fires whenever an error occurs. Errors may originate from `getBoardObjectContent`, `replaceBoardObjectContent`, or `appendBoardObjectContent`.

For `getBoardObjectContent` errors, the corresponding promise is rejected **first**, then all registered error handlers are called.

Returns an unsubscribe function.

```js
const unsubscribe = alleo.onError(({ index, error, requestId }) => {
    console.error(`Object #${index} error (requestId=${requestId}):`, error)
})

// Later: stop listening
unsubscribe()
```

---

### `fetchProtectedUrlJSON` / `fetchProtectedUrlText` / `fetchProtectedUrlBinary`

```ts
fetchProtectedUrlJSON(keyId
:
string | null, input
:
RequestInfo | URL, init ? : RequestInit
):
Promise<unknown>
fetchProtectedUrlText(keyId
:
string | null, input
:
RequestInfo | URL, init ? : RequestInit
):
Promise<string>
fetchProtectedUrlBinary(keyId
:
string | null, input
:
RequestInfo | URL, init ? : RequestInit
):
Promise<ArrayBuffer>
```

**Always prefer these over a plain `fetch()` whenever the board app needs to download anything from the internet.** A plain `fetch()` is blocked. `keyId` controls the mode:

- **`keyId: null`** - a **public, unauthenticated** fetch. Use this for any request that doesn't carry a secret, token, password, or API key.
- **`keyId: '<string>'`** - **the only supported way for embedded content to call a third-party API that requires authentication** (an API key, bearer token, or any other credential). The iframe never sees, holds, or sends the credential itself - the parent widget attaches it server-side and enforces which URLs may be called.

Never hard-code an API key/secret in the HTML/JS you generate, and never attempt to pass a secret through the `keyId: null` (public) path or a plain `fetch()`; those only work for public, unauthenticated resources.

```js
// Public, unauthenticated fetch
const data = await alleo.fetchProtectedUrlJSON(null, 'https://api.example.com/data?id=42')
```

```js
// Authenticated fetch using a configured backend connection
const data = await alleo.fetchProtectedUrlJSON('weatherApi', 'https://api.example.com/v1/forecast?city=Berlin')
```

- `keyId` is `null` for a public/unauthenticated fetch, or a string identifying **which** configured backend connection to use for an authenticated call. A non-null `keyId` must match one of the keys of the `allowedProtectedBackends` object in the board app's [import footer](./IMPORT-FOOTER.md#protected-backend-connections) (or configured directly in the board app's settings).
- `input` must be an `https://` URL. For a non-null `keyId` it is checked against that connection's configured `allowedUrls` - a request to any other URL is rejected. There is **no way around this allow-list** from inside the iframe.
- `init` is forwarded like a normal `fetch()` (`method`, `headers`, `body`, etc.) - omit any `Authorization`/API-key header yourself for authenticated calls; the parent widget injects the real credential according to the connection's configured `method`/`template`.
- Requires **Enable Alleo board features for enclosed content** + **Allow use of protected backends** in the board app's settings for both the `keyId: null` and authenticated cases. An authenticated call additionally needs at least one entry in **Allowed protected backends** matching `keyId`, and a board owner must enter the actual credential once via the board app's "Configure External Connection" context-menu action - the footer/settings only declare **which** endpoints are allowed, never the secret value itself.

```js
// POST with a JSON body - the auth header/query param is added automatically by the parent widget
const text = await alleo.fetchProtectedUrlText('crmApi', 'https://api.example.com/v1/contacts', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ name: 'Ada Lovelace' }),
})
```

`fetchProtectedUrlBinary` resolves with the raw `ArrayBuffer` - use it for images, audio, or other non-text payloads; `fetchProtectedUrlText` decodes the body as UTF-8 text; `fetchProtectedUrlJSON` additionally parses it with `JSON.parse`. All three reject if the response status is outside the `2xx` range, if the request times out (60 s), or if a non-null `keyId` has no matching, correctly-configured backend.

---

### `openProtectedWebSocket`

```ts
openProtectedWebSocket(keyId: string, url: string | URL, protocols?: string | string[]): AlleoProtectedWebSocket
```

Opens a **live, authenticated WebSocket connection** through the same backend proxy as `fetchProtectedUrl*`. Use it for real-time services that need a key or token (live prices, chat, streaming AI, push updates). The real socket lives in the parent widget, which adds the credential to the handshake; the iframe only exchanges messages and never sees the secret.

```js
const socket = alleo.openProtectedWebSocket('liveQuotes', 'wss://stream.example.com/v1/quotes')
socket.onopen = () => socket.send(JSON.stringify({ subscribe: ['AAPL', 'MSFT'] }))
socket.onmessage = (event) => console.log(JSON.parse(event.data))
socket.onerror = (event) => console.warn('WebSocket error', event.message)
socket.onclose = (event) => console.log('closed', event.code, event.reason)
```

- Returns an `AlleoProtectedWebSocket`, which behaves like a browser `WebSocket`: `readyState` (`CONNECTING` 0, `OPEN` 1, `CLOSING` 2, `CLOSED` 3), `send(data)`, `close(code?, reason?)`, `protocol`, `extensions`, `url`, `binaryType` (`'blob'` by default, or `'arraybuffer'`), the `onopen` / `onmessage` / `onerror` / `onclose` properties, and `addEventListener()`. Error events carry a readable `event.message`.
- `send()` accepts strings (text frames) and `ArrayBuffer`, typed arrays, `DataView`, or `Blob` (binary frames). Like `WebSocket`, it throws `InvalidStateError` while still connecting - send from `onopen` or later.
- `keyId` is **required** and must match a key of `allowedProtectedBackends` whose schema declares `"connection": "WebSocket"` and lists the exact `wss://` URL in `allowedUrls` (see the [import footer](./IMPORT-FOOTER.md#protected-backend-connections)). `url` must start with `wss://`. A missing `keyId` or a non-`wss://` URL throws immediately. **There is no public (`null`) variant**: for a public WebSocket server, use the native `new WebSocket(url)` directly.
- Requires **Enable Alleo board features for enclosed content** + **Enable backend proxy for secure API and WebSocket access**, plus a credential entered by a board owner via "Configure External Connection".
- A refused or failed connection fires `error` and then `close`. Code `1008` means the board app refused it (feature off, URL not allowed, no key configured, too many connections, rate limit) - do not retry automatically in that case. Code `1006` means the connection failed or was lost - retrying after a delay is fine.
- Limits (organization configurable): at most **4** open connections per board app, outgoing messages up to **1 MB**, and at most 20 connection attempts and 500 sent messages per 10 seconds. A rejected message fires `error` without closing the connection.
- Connections are **per user and not synchronized**. They are closed whenever the board app reloads, scrolls off-screen (when "Unload when off-screen" is on), or its settings change. Open them after `alleo.initialize()` and reconnect from `onclose` when the connection is still needed.
- There is no `bufferedAmount` back-pressure: keep message rates reasonable.

---

## Microphone (`alleo.mic`)

The iframe runs in a sandboxed origin and cannot call `navigator.mediaDevices.getUserMedia()` itself. The `alleo.mic` namespace delegates capture to the parent Alleo widget over `postMessage`. The parent records the microphone, slices the stream into short audio chunks (**maximum 200 ms per chunk**) and forwards them back to the iframe, where the library reassembles them into a live `MediaStream` you can use just like a normal `getUserMedia` result.

Requires **Enable Alleo board features** and **Allow content access to the microphone** in the widget settings. The first call to `alleo.mic.start()` triggers a browser permission prompt on the parent page.

### `mic.start`

`mic.start(options?: { timeslice?: number; mimeType?: string; sampleRate?: number; audioBitsPerSecond?: number }): void`

Asks the parent to start capturing audio. The resulting `MediaStream` is delivered to handlers registered via `mic.onTrack`. Errors (including permission denial) are reported via `mic.onError`.

| Option               | Type     | Default | Description                                                  |
| -------------------- | -------- | ------- | ------------------------------------------------------------ |
| `timeslice`          | `number` | `100`   | Chunk duration in **milliseconds**, clamped to `[20, 200]`.  |
| `mimeType`           | `string` | _auto_  | Preferred container/codec (e.g. `'audio/webm;codecs=opus'`). |
| `sampleRate`         | `number` | _auto_  | Preferred sample rate in Hz (e.g. `48000`, `16000`).         |
| `audioBitsPerSecond` | `number` | _auto_  | Preferred audio bitrate.                                     |

```js
alleo.mic.start({ timeslice: 100 })
```

### `mic.stop`

`mic.stop(): void`

Asks the parent to stop capturing. The live `MediaStream` is ended and its tracks are stopped.

### `mic.onTrack`

`mic.onTrack(handler: (stream: MediaStream) => void): () => void`

Registers a callback that receives a live `MediaStream` whenever the microphone starts capturing. The callback fires **once per capture session**, as soon as the first audio chunk arrives. Use it just like a stream from `getUserMedia`:

```js
alleo.mic.onTrack((stream) => {
    const audio = new Audio()
    audio.srcObject = stream
    audio.play()

    console.log('Live mic stream received')
})

alleo.mic.start()
```

You can also pipe the stream into the Web Audio API, `RTCPeerConnection.addTrack()`, `MediaRecorder`, etc.

If a stream is already live when the handler is registered, it is invoked immediately with the existing stream. Returns an unsubscribe function.

> **Note:** internally the library reassembles the parent's encoded chunks via `MediaSource` + a hidden `<audio>` element and exposes `HTMLMediaElement.captureStream()`. This means the browser must support both APIs (Chrome, Edge, Firefox, Opera all do).

### `mic.onStarted` / `mic.onStopped` / `mic.onError`

```js
alleo.mic.onStarted(({ mimeType, sampleRate, timeslice }) => {
    console.log('capturing', mimeType, sampleRate, timeslice)
})

alleo.mic.onStopped(() => {
    console.log('mic stopped')
})

alleo.mic.onError(({ error }) => {
    console.error('mic error', error)
})
```

Each returns an unsubscribe function.

<details>
<summary>Full sample</summary>

```html
<!doctype html>
<html lang="en">
    <head>
        <meta charset="UTF-8" />
        <meta name="viewport" content="width=device-width, initial-scale=1.0" />
        <title>Alleo Board App - Microphone</title>
        <!-- =============== Configuration =============== -->
        <script>
            const settings = {
                /** @type {number} Audio chunk duration in milliseconds (20-200). */
                timeslice: 100,
            }
        </script>
        <style>
            body {
                /* Defaults - alleo.initialize() overrides these with the widget's configured theme */
                --alleo-background-color: #051825;
                --alleo-text-color: #f9fff6;
                --alleo-primary-color: #6da8ff;
                --alleo-font: 'PT Root UI', Roboto, 'Helvetica Neue', 'Ubuntu Sans', Helvetica, Verdana, sans-serif;
            }
        </style>
        <!-- ============= END Configuration ============= -->
        <style>
            body {
                margin: 0;
                padding: 16px;
                font-family: var(--alleo-font, sans-serif);
                font-size: 16px;
                background: var(--alleo-background-color);
                color: var(--alleo-text-color);
            }

            button {
                padding: 8px 12px;
                margin: 0 8px 8px 0;
                border: none;
                font: inherit;
                background: color-mix(in srgb, var(--alleo-primary-color) 70%, black);
                color: var(--alleo-text-color);
            }
        </style>
    </head>
    <body>
        <EWidgetSDK />
        <button id="start">Start mic</button>
        <button id="stop">Stop mic</button>
        <audio id="monitor" controls></audio>

        <script>
            /**
             * MicDemo - plays the live microphone stream captured by the parent widget.
             */
            class MicDemo {
                /**
                 * Registers all listeners before initialization.
                 * @param {HTMLAudioElement} monitorElement - The audio element that plays the stream.
                 */
                constructor(monitorElement) {
                    /** @type {HTMLAudioElement} The audio element that plays the stream. */
                    this.monitor = monitorElement
                    alleo.mic.onError(({ error }) => console.error('MicDemo: mic error', error))
                    alleo.mic.onTrack((stream) => this.playStream(stream))
                    document.getElementById('start').addEventListener('click', () => this.startMic())
                    document.getElementById('stop').addEventListener('click', () => this.stopMic())
                }

                /**
                 * Initializes the SDK; initialize() fires `onloaded` automatically.
                 */
                async start() {
                    await alleo.initialize()
                }

                /**
                 * Starts capturing the microphone.
                 */
                startMic() {
                    alleo.mic.start({ timeslice: settings.timeslice })
                    console.log('MicDemo.startMic: start requested')
                }

                /**
                 * Stops capturing the microphone.
                 */
                stopMic() {
                    alleo.mic.stop()
                    console.log('MicDemo.stopMic: stop requested')
                }

                /**
                 * Plays a live microphone stream.
                 * @param {MediaStream} stream - The live microphone stream.
                 */
                playStream(stream) {
                    this.monitor.srcObject = stream
                    this.monitor.play()
                    console.log('MicDemo.playStream: live mic stream received')
                }
            }

            new MicDemo(document.getElementById('monitor')).start()
        </script>
    </body>
</html>
```

</details>

---

## Limitations

Due to security limitations (sandboxed iframe), the board app code cannot use some html/javascript features.

This includes:

- **`localStorage` / `sessionStorage`** - Web Storage APIs are blocked; use `setSyncedStatus` / `onSyncedStatusUpdate` to persist and share state instead.
- **`document.cookie`** - Cookie access is blocked.
- **`IndexedDB`** - The IndexedDB API is unavailable.
- **`window.open()`** - Opening new windows or tabs is blocked.
- **`alert()`, `confirm()`, `prompt()`** - Modal dialogs are blocked.
- **Top-level navigation** - The iframe cannot navigate the parent page (e.g. `window.top.location = ...`).
- **Geolocation** - `navigator.geolocation` is unavailable.
- **Camera / Microphone** - `navigator.mediaDevices.getUserMedia()` is blocked. Microphone access is available indirectly through the [`alleo.mic`](#microphone-alleomic) bridge.
- **Screen capture** - `navigator.mediaDevices.getDisplayMedia()` is blocked.
- **Notifications** - The `Notification` API is blocked.
- **Clipboard write** - `navigator.clipboard.writeText()` and similar write operations are blocked.
- **Fullscreen** - `element.requestFullscreen()` is blocked.
- **Pointer Lock** - `element.requestPointerLock()` is blocked.
- **Service Workers** - Registering a service worker (`navigator.serviceWorker.register()`) is blocked.
- **Payment Request API** - `new PaymentRequest(...)` is blocked.
- **Web Bluetooth / Web USB** - `navigator.bluetooth` and `navigator.usb` are unavailable.
- **WebAuthn / Credential Management** - `navigator.credentials` is blocked.
- **Device sensors** - Accelerometer, gyroscope, ambient light sensor, etc. are unavailable.
- **Shared origin** - The iframe runs in a unique opaque origin, so it cannot access resources from the parent page via `document.domain` or same-origin APIs.
- **Authenticated WebSockets** - A native `new WebSocket()` cannot carry a stored credential. Use [`openProtectedWebSocket`](#openprotectedwebsocket) for WebSocket services that need a key; native WebSockets still work for public servers.

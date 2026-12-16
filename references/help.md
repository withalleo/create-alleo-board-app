The Board App widget lets you **embed content inside your board** in a secure, separate frame. A new app shows a placeholder icon until you import an app or choose a source, unless your organization has configured other starting content.

You can embed a **website** (by its web address), your own **custom HTML** code, or an **uploaded file**, such as an HTML page.

It is built for showing live content on the board, and it gives you control over **security**, **permissions**, and **how people can interact** with the content.

The Board App widget is in beta and may change significantly. Use it with caution.

## How to use

### Show your own HTML

1. Open the settings dialog and go to the **Custom source** tab.
2. Under **Source for your app**, choose **Custom HTML (copy-paste your content)**.
3. Paste your code into **Custom HTML**. You can paste a full page or a fragment.
4. If your code uses JavaScript, go to the **Security** tab and turn on **Allow scripts**.
5. Close the settings dialog.

### Show an uploaded file

1. Open the settings dialog and go to the **Custom source** tab.
2. Under **Source for your app**, choose **File (select from the file assets)**.
3. Choose a file in **File**, or upload one.

Use **Import** for a packaged board app when you also want to apply its saved settings.

### Show a website

1. Open the settings dialog and go to the **Custom source** tab.
2. Under **Source for your app**, choose **URL (use any https:// URL)**.
3. Enter the address in **URL**. Use an address that starts with `https://`. Addresses that start with `http://` also work, but `https://` is recommended.
4. Close the settings dialog.

Some websites do not allow being shown inside another page. The board app cannot change that. If you own the website, ask your web developer to allow your Alleo address.

### Import a board app file

New board app files use `.AlleoBoardApp.txt`. You can still import `.AlleoBoardApp`, `.Alleo-eWidget.txt`, and `.Alleo-eWidget` files. Existing board apps keep using the same SDK and inclusion tag; no code changes are needed for the rename.

Use the **Import** tab to set up the board app from a board app file, such as a file created with AI or a file exported from another board app. Board owners without authoring access can import files from their organization's assets. Local files and other asset locations require authoring access. See **Import** under Settings.

### Limitations

- Content cannot save data in the browser. Use **Enable synchronizing status** under **Board features** for data that must be kept.
- Pop-up windows, downloads, full screen, and alert boxes are blocked unless your organization allows them.
- Camera, screen sharing, and location are not available.
- Direct requests to other websites may fail. Use the protected connection for internet data (see **Enable backend proxy for secure API and WebSocket access** under Board features).
- With **Unload when off-screen** on, the content reloads each time it comes back into view, so it starts over.
- Your organization may turn some of these options off or lock them.
- Strict security applies to every user, including board owners with authoring access. It blocks the microphone, orientation lock, and unsecure options, and keeps the referrer policy at **no-referrer**, even after an import.

## Widget bar

The board app adds these buttons to the widget bar:

### Background color

Changes the background color of the board app. You can pick a color or set it to transparent. The button appears only when **Background color** is ticked under **Enable UI selectors** and board features are on. The content receives the color only when board features are on.

### Primary color

Changes the primary (accent) color that your content can use. The button appears only when **Primary color** is ticked under **Enable UI selectors** and board features are on.

### Text color

Changes the text color that your content can use. The button appears only when **Text color** is ticked under **Enable UI selectors** and board features are on.

### Font

Changes the font that your content can use. The button appears only when **Font picker** is ticked under **Enable UI selectors** and board features are on.

### Configure External Connection `<connection name>`

Opens a dialog where the board owner enters the key for an external connection, such as an API key. Alleo stores the key, and the content never sees it. One button appears for each connection that the board app uses. Only board owners see these buttons, and they appear when **Enable backend proxy for secure API and WebSocket access (including 3rd party services)** is on.

## Settings

Open the settings dialog with the board app's settings button. The settings are grouped in tabs.

### Import

Board owners see this tab. Without authoring access, it contains only **Pick from organization assets**. Owners with authoring access can also upload a local file and access the creation tools.

#### Pick from organization assets

Shown to board owners without authoring access. Choose a board app file from your organization's assets, review its requested features, and confirm the import. Files from other asset locations are excluded, even if you navigate to those locations in the picker. This option does not open a local file upload.

The app's saved features are enabled after import, subject to your organization's security limits. You can select the board objects it may use and a container for new content during the import. If the file updates the current app, applicable appearance, size, board-object selections, container, and synchronized state are kept for review. Canceling leaves the app unchanged.

#### Pick from the assets

Shown to board owners with authoring access. Opens the asset picker, starting with your organization's assets. You can choose another available asset location. Importing replaces the current content and settings after you review its requested features. If the file is an update of the board app already on the board, the colors, font, and board app size are kept. Board objects, the container for new content, and synced state are kept when the new file still uses them. A message lists what is kept.

#### Upload file

Works like **Pick from the assets**, but you choose the file from your computer. Requires a board owner with authoring access.

#### Download AI skills

Downloads the board app creator skills for AI coding agents, including Claude, Codex, GitHub Copilot, Cursor, and Gemini CLI. Follow the installation instructions included in the download. If the download fails, the board app tries to open it in a new tab.

#### AI skill on github

Opens the board app creator skill repository in a new tab.

#### Board app creator on ChatGPT

Opens a ready-made chat that helps you create a board app, in a new tab.

#### Introduction to board apps

Opens an introduction to board apps in a new tab.

#### Help

Opens the help for this board app.

### Custom source

This tab is available only to board owners with authoring access.

#### Source for your app

Choose **Empty app (shows default placeholder)** to display the placeholder. This is the default. Choose **Custom HTML**, **URL**, or **File** to enter or select content. Only the field for your choice appears.

#### Custom HTML

The HTML code to show, either a full page or a fragment. Required when you choose **Custom HTML**. Your organization can configure the empty app's placeholder separately.

#### URL

The web address to show. Required when you choose **URL**. Enter a valid address starting with `https://` (or `http://`). Invalid addresses show an error in the settings dialog and cannot be saved.

#### File

Required when you choose **File**. Select an HTML, HTM, XHTML, SVG, or board app file from the available assets. This displays the file contents. To apply a board app's saved settings, use **Import**.

### Display

#### Unload when off-screen

When on, the content is removed while the board app is outside the visible part of the board, and it loads again when the board app comes back into view. This saves resources, but the content starts over each time. Default: on.

#### Enable UI selectors

Choose which color and font controls appear on the widget bar: **Background color**, **Primary color**, **Text color**, and **Font picker**. None is ticked by default. This list is hidden until **Enable Alleo board features for enclosed content** is on.

#### Disable all user interactions with the content

Blocks clicks, taps, typing, and other input inside the content. Default: off.

#### Disable scrolling the content

Stops the content from scrolling. Other interactions still work. Default: off.

#### Show zoom out button automatically

When on, a zoom out button appears on the board while the board app is zoomed in, so you can return to the normal view. Default: on. This option is listed only when user interactions with the content are not disabled.

#### Content can go fullscreen

Lets the content use the full screen. Only listed when your organization allows unsecure options. Default: off.

#### Allow file downloads

Lets the content download files. Only listed when your organization allows unsecure options. Default: off.

#### Allow opening pop-up windows

Lets the content open pop-up windows. Only listed when your organization allows unsecure options. Default: off.

### Security

This tab is available only to board owners with authoring access. Organization security restrictions still apply to them.

#### Allow scripts

Lets the content run JavaScript. Most modern websites and interactive content need it. Default: on. Hidden when your organization turns scripts off.

#### Allow forms to be submitted

Lets the content submit forms, for example for surveys or sign-in. Default: on. Hidden when your organization turns forms off.

#### Allow content to use the Pointer Lock API

Lets the content take control of the mouse pointer, for example in games. Only listed when your organization allows unsecure options. Default: off.

#### Allow the iframe to lock screen orientation

Lets the content lock the screen orientation on phones and tablets. Hidden when your organization requires strict security. Default: off.

#### Treat content as being from the same origin

Lets the content act as if it came from the same website as the board, which removes an important protection. Not recommended: do not turn this on unless you know the risks. Only listed when your organization allows unsecure options. Default: off.

#### Allow opening modal windows

Lets the content open modal windows, such as alert boxes. Only listed when your organization allows unsecure options. Default: off.

#### Allow the iframe to navigate the window

Lets the content send the browser window to another page after a click. Only listed when your organization allows unsecure options. Default: off.

#### Allow the iframe to start a presentation

Lets the content start a presentation mode. Only listed when your organization allows unsecure options. Default: off.

#### Referrer policy

Controls how much address information the content sends to other websites that it loads. Choose **no-referrer** (default), **origin**, or **strict-origin**. Hidden when your organization requires strict security, which forces **no-referrer**.

### Board features

Board owners with authoring access can change the feature switches. Other editors and owners see only **Whitelisted board objects**, when board features and board-object access are already enabled. Owners without authoring access can install an app's saved feature switches by importing it from organization assets.

#### Enable Alleo board features for enclosed content

Lets the content talk to the board. Turn it on only if your content uses the Alleo Board App SDK. The options below are hidden, or have no effect, until this is on. Default: off.

#### Open help

Opens the help for this board app.

#### Enable adding new content to the board

Lets the content add sticky notes, notepads, images, videos, and HTML objects to the board. Creating and initializing HTML board apps additionally requires a board owner with authoring access. Other content types use their normal board edit permissions. Default: off.

#### Container for new content

Where new objects from the content are placed: inside a container on the board, or **Do not add to container**. Only shown when adding new content is on. Default: **Do not add to container**.

#### Enable synchronizing status

Shares the status that the content sends with everyone who has the board app open. Default: off.

#### Enable backend proxy for secure API and WebSocket access (including 3rd party services)

Lets the content make web requests through the board's secure connection. Content needs this to reach internet services, including public data. Services that need a key use a connection that the board owner sets up with **Configure External Connection** in the widget bar. The same connections also let the content keep a live WebSocket (`wss://`) connection open to a service, for example for real-time updates. Live connections need a key, stay open only while the board app is loaded, and are closed when it reloads or unloads off-screen. Default: off.

#### Allow access to the microphone

Lets the content record audio from the microphone. Browsers still ask for permission. Hidden and turned off automatically when your organization requires strict security. Default: off.

#### Allow access to URL parameters (starting with "\_\_embed\_\_")

Lets the content read URL parameters of the board page whose names start with `__embed__`. The prefix is removed from the names. Default: off.

#### Allow access to the current user profile

Lets the content read the name, email, and organization of the person viewing the board. Default: off.

#### Allow content to expose its state

Lets the content publish its current values, so other board items can read them in action flows. See **Action flow values** under Actions. Default: off.

#### Enable reading/writing board object content

Lets the content read and change the text of the board objects in the list below. Default: off.

#### Whitelisted board objects

The board objects the content may read and change. The content refers to them by position in this list, starting at 1. Only the objects in this list can be used. Used only when reading and writing board object content is on. Default: empty.

### Actions

Board owners with authoring access define the actions your content uses in this tab. Imported action definitions work without authoring access. Their details are described under Actions below.

#### Enabled outgoing triggers

The actions that your content can start on the board. Each one has a label, an action id that your content uses, and optional parameters. See **Triggers** under Actions. Only shown when board features are on.

#### Enabled incoming actions

The actions from the board that your content can receive. Each one has a label, an action id, and optional parameters. See **Effects** under Actions. Only shown when board features are on.

### Export

#### Download this board app

Available to board owners with authoring access. Save any edits and reopen settings before downloading. The file includes the saved content, settings, and any help included with the app. You can import it on another board. Data entered while using the app stays on the original board.

## Actions

You define your own triggers and incoming actions in the **Actions** tab, and the board app adds the items below. Other board items can also request content replacement.

### Triggers

#### Your own triggers

Each trigger you add in the **Actions** tab can be started by your content, for example when a user clicks a button. Starting a trigger sends it to the board, together with the data for its parameters. Only the action ids listed in the **Actions** tab are accepted.

- Parameters: the parameters you define for each trigger in the **Actions** tab, with their labels and types.

### Effects

#### Your own incoming actions

Each incoming action you add in the **Actions** tab can receive data from the board and pass it to your content.

- Parameters: the parameters you define for each action in the **Actions** tab, with their labels and types.

#### Replace content

Replaces the app's HTML, website, or source file when another board item requests it. Each request requires a board owner with authoring access. Other users see a permission error and the existing content stays unchanged. Unavailable for integrated apps. Organization security restrictions still apply to replacement content.

- Choose Custom HTML, URL, or File and supply the HTML, web address, or asset identifier.
- Choosing the empty app clears the stored HTML, web address, and file selection and shows the placeholder.

### Action flow values

#### Values from your content

When **Allow content to expose its state** is on, your content can publish live values, such as a score or a status. Other board items can read these values in action flows. The names and types come from your content. The values are not saved: the content must publish them again after the board app reloads.

## Tips

- Only board owners with authoring access can directly change the source, Security-tab options, feature switches, and action definitions. Other board owners can import organization apps and change Display options. Editors and owners can change the whitelisted board objects when that feature is on.
- Keep important data in **Enable synchronizing status**, not only on the screen. The content reloads when it comes back into view if **Unload when off-screen** is on.
- If a website shows a blank board app, check that its address starts with `https://`. Some websites also refuse to be shown inside another page.
- Your organization may turn some features off or lock them. If a setting you need is missing, ask your organization's Alleo administrator.

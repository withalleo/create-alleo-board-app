# Backend Proxy Samples - Authenticated APIs in an Alleo board app

Companion to [AI-INSTRUCTIONS.md](./AI-INSTRUCTIONS.md) (the source of truth). It gives ready-made **footer + call** pairs for common services that need an API key, token, or login. Pick the closest sample, keep its `method` / `template` / `externalSecretProvider`, and narrow `allowedUrls` to the endpoints your HTML really calls.

Read the [Protected backend connections](./AI-INSTRUCTIONS.md#protected-backend-connections-footer) section of AI-INSTRUCTIONS.md first. The rules there always win over this file.

---

## How to use a sample

Every sample shows two parts:

1. **Footer fragment** - the `allowedProtectedBackends` entry to merge into the `WIDGETSETTINGS` footer. Every footer that uses one also needs `"enableIframeCommunication": true`, `"enableBackendProxy": true`, and the used `fetchProtectedUrl*` / `openProtectedWebSocket` names in `requiredAPIfunctions`. The fragments use `jsonc` comments for explanation only - **the real footer must be plain JSON with no comments**.
2. **Call** - the matching `alleo.fetchProtectedUrl*` call (or `alleo.openProtectedWebSocket` for [live connections](#live-connections-websocket)). The `keyId` (first argument) must be identical to the key in the footer. The calls are partial snippets - in a real board app they live inside a board app class method, after the SDK is loaded.

Also tell the user, in the plan and in `WIDGETHELP`:

- which service account / API key the board owner needs,
- which values to enter when Alleo asks for the key after import (or later via **Configure External Connection `<keyId>`**),
- that the key is stored by Alleo and is never visible to the board app.

Never put the key itself in the HTML, the footer, or the conversation.

## Quick reference

| Service                                                                             | `keyId` (suggested)              | `method`       | `template`                                        | Provider                    |
| ----------------------------------------------------------------------------------- | -------------------------------- | -------------- | ------------------------------------------------- | --------------------------- |
| [OpenAI](#openai-chat-images-speech)                                                | `AiService`, `AiService-*`       | `"Header"`     | `"Authorization=Bearer {{secret.token}}"`         | -                           |
| [Azure OpenAI](#azure-openai)                                                       | `azureOpenAi`                    | `"Header"`     | `"api-key={{secret.token}}"`                      | -                           |
| [Anthropic Claude](#anthropic-claude)                                               | `anthropic`                      | `"Header"`     | `"x-api-key={{secret.token}}"`                    | -                           |
| [Google Gemini](#google-gemini)                                                     | `gemini`                         | `"Header"`     | `"x-goog-api-key={{secret.token}}"`               | -                           |
| [OpenWeatherMap](#openweathermap)                                                   | `OpenWeatherMapApiKey`           | `"QueryParam"` | `"appid={{secret.token}}"`                        | -                           |
| [Google Maps web services](#google-maps-geocoding-and-static-maps)                  | `googleMaps`                     | `"QueryParam"` | `"key={{secret.token}}"`                          | -                           |
| [Google Sheets / Drive (public)](#google-sheets-and-drive-public-files-api-key)     | `googleApiKey`                   | `"QueryParam"` | `"key={{secret.token}}"`                          | -                           |
| [Google Drive (private)](#google-drive-private-files-oauth2)                        | `googleDrive`                    | `"Header"`     | `"Authorization=Bearer {{providerResponse}}"`     | ✅ (via your token service) |
| [Google Docs](#google-docs-oauth2)                                                  | `googleDocs`                     | `"Header"`     | `"Authorization=Bearer {{providerResponse}}"`     | ✅ (via your token service) |
| [Microsoft Teams (Workflows)](#microsoft-teams-post-to-a-channel-workflows-webhook) | `teamsWorkflow`                  | `"QueryParam"` | `"sig={{secret.token}}"`                          | -                           |
| [Microsoft Graph](#microsoft-graph-teams-outlook-sharepoint)                        | `msGraph`                        | `"Header"`     | `"Authorization=Bearer {{providerResponse}}"`     | ✅ (via your token service) |
| [Slack](#slack)                                                                     | `slack`                          | `"Header"`     | `"Authorization=Bearer {{secret.token}}"`         | -                           |
| [GitHub](#github)                                                                   | `github`                         | `"Header"`     | `"Authorization=Bearer {{secret.token}}"`         | -                           |
| [Notion](#notion)                                                                   | `notion`                         | `"Header"`     | `"Authorization=Bearer {{secret.token}}"`         | -                           |
| [Airtable](#airtable)                                                               | `airtable`                       | `"Header"`     | `"Authorization=Bearer {{secret.token}}"`         | -                           |
| [Jira Cloud](#jira-cloud-basic-auth)                                                | `jira`                           | `"Header"`     | `"Authorization=Basic {{secret.token}}"`          | -                           |
| [SendGrid / Resend](#sendgrid-and-resend-email)                                     | `SendGridApiKey`, `ResendApiKey` | `"Header"`     | `"Authorization=Bearer {{secret.token}}"`         | -                           |
| [DeepL](#deepl)                                                                     | `deepl`                          | `"Header"`     | `"Authorization=DeepL-Auth-Key {{secret.token}}"` | -                           |
| [NewsAPI](#newsapi)                                                                 | `newsApi`                        | `"Header"`     | `"X-Api-Key={{secret.token}}"`                    | -                           |
| [Own API with login](#your-own-api-with-a-usernamepassword-login)                   | `myBackend`                      | `"Header"`     | `"Authorization=Bearer {{providerResponse}}"`     | ✅                          |
| [Finnhub live trades (WebSocket)](#finnhub-live-trades)                             | `finnhub`                        | `"QueryParam"` | `"token={{secret.token}}"`                        | -                           |
| [Deepgram live transcription (WebSocket)](#deepgram-live-transcription)             | `deepgram`                       | `"Header"`     | `"Authorization=Token {{secret.token}}"`          | -                           |

Endpoints, API versions, and model names below were correct when written; check the provider's current docs when the user asks for a specific feature.

---

## Common rules for every sample

- **Use `https://` URLs only** for `fetchProtectedUrl*`, and `wss://` URLs only for `openProtectedWebSocket`. Other schemes are rejected.
- **`allowedUrls` without a query string.** Matching ignores `?…` and allows the listed path plus anything below it after a `/`. Keep the list as narrow as the board app allows.
- **Never add the credential header/parameter yourself.** The proxy adds it from `template`. Do send other non-secret headers the API needs (`Content-Type`, `anthropic-version`, `Notion-Version`, `Accept`, …).
- **Bodies:** use `JSON.stringify(...)`, an `ArrayBuffer`, or a `Blob`. `FormData` can't be sent, so multipart uploads (e.g. audio transcription) need a hand-built multipart `Blob` with your own boundary.
- **No streaming over `fetchProtectedUrl*`.** Responses arrive in one piece; set `stream: false` (or leave it out) on AI APIs. When the service offers a WebSocket API for live data, use [`openProtectedWebSocket`](#live-connections-websocket) instead.
- **Error handling:** any non-2xx response throws an `Error` that contains only the status code (the error body is not available). Use `try/catch`, show a short message, and (if relevant) suggest the board owner checks the key via **Configure External Connection**.
- **Preferred shared keys** (`OpenWeatherMapApiKey`, `GoogleMapsApiKey`, `SendGridApiKey`, `ResendApiKey`, `AiService`, `AiService-ImageGenerate`, `AiService-SpeechRecognition`, `AiService-TextToSpeech`) may already be set up by the organization. Use them for the endpoints listed in AI-INSTRUCTIONS.md. For other endpoints of the same service, use your own `keyId` so the board owner sets up a matching key.

---

## AI services

### OpenAI (chat, images, speech)

Bearer key in the `Authorization` header. Use the preferred keys so an organization-wide AI key works without setup.

```jsonc
"allowedProtectedBackends": {
    "AiService": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://api.openai.com/v1/chat/completions"]
            }
        ]
    },
    "AiService-TextToSpeech": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://api.openai.com/v1/audio/speech"]
            }
        ]
    }
}
```

```js
/** Asks the chat model for a short answer. */
async askAi(question) {
    const completion = await alleo.fetchProtectedUrlJSON('AiService', 'https://api.openai.com/v1/chat/completions', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: 'gpt-4o-mini', messages: [{ role: 'user', content: question }] }),
    })
    return completion.choices[0].message.content
}

/** Converts text to speech and plays it. Binary response → fetchProtectedUrlBinary. */
async speak(text) {
    const audio = await alleo.fetchProtectedUrlBinary('AiService-TextToSpeech', 'https://api.openai.com/v1/audio/speech', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ model: 'gpt-4o-mini-tts', voice: 'alloy', input: text, response_format: 'mp3' }),
    })
    new Audio(URL.createObjectURL(new Blob([audio], { type: 'audio/mpeg' }))).play()
}
```

Image generation follows the same pattern with `keyId` `AiService-ImageGenerate` and `https://api.openai.com/v1/images/generations` (request `response_format: "b64_json"` and show it as a `data:` URL).

### Azure OpenAI

Azure uses an `api-key` header and a resource-specific host. Ask the user for the resource name and deployment name; they are not secret, so they go into the configuration section and into `allowedUrls`.

```jsonc
"allowedProtectedBackends": {
    "azureOpenAi": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "api-key={{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://my-resource.openai.azure.com/openai/deployments/my-gpt-deployment/chat/completions"]
            }
        ]
    }
}
```

```js
const url = `https://${settings.azureResource}.openai.azure.com/openai/deployments/${settings.azureDeployment}/chat/completions?api-version=2024-10-21`
const result = await alleo.fetchProtectedUrlJSON('azureOpenAi', url, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ messages: [{ role: 'user', content: 'Summarize this board' }] }),
})
```

### Anthropic Claude

Key in the `x-api-key` header. The `anthropic-version` header is not secret - send it from the iframe.

```jsonc
"allowedProtectedBackends": {
    "anthropic": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "x-api-key={{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://api.anthropic.com/v1/messages"]
            }
        ]
    }
}
```

```js
const message = await alleo.fetchProtectedUrlJSON('anthropic', 'https://api.anthropic.com/v1/messages', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'anthropic-version': '2023-06-01' },
    body: JSON.stringify({ model: 'claude-sonnet-4-5', max_tokens: 512, messages: [{ role: 'user', content: 'Hello!' }] }),
})
const text = message.content.map((part) => part.text || '').join('')
```

### Google Gemini

Key in the `x-goog-api-key` header (preferred over the `?key=` query parameter for Gemini).

```jsonc
"allowedProtectedBackends": {
    "gemini": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "x-goog-api-key={{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"]
            }
        ]
    }
}
```

```js
const result = await alleo.fetchProtectedUrlJSON(
    'gemini',
    'https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent',
    {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ contents: [{ parts: [{ text: 'Write a haiku about whiteboards' }] }] }),
    },
)
const text = result.candidates[0].content.parts.map((part) => part.text).join('')
```

---

## Weather, maps, and data

### OpenWeatherMap

Key in the `appid` query parameter. `OpenWeatherMapApiKey` is a preferred shared key for the current-weather endpoint.

```jsonc
"allowedProtectedBackends": {
    "OpenWeatherMapApiKey": {
        "backendSchemas": [
            {
                "method": "QueryParam",
                "template": "appid={{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://api.openweathermap.org/data/2.5/weather"]
            }
        ]
    }
}
```

```js
const city = encodeURIComponent(settings.city)
const weather = await alleo.fetchProtectedUrlJSON(
    'OpenWeatherMapApiKey',
    `https://api.openweathermap.org/data/2.5/weather?q=${city}&units=metric`,
)
```

If the board app also needs the 5-day forecast (`/data/2.5/forecast`), use your own `keyId` (e.g. `openWeather`) and list both endpoints in its `allowedUrls`.

### Google Maps (Geocoding and Static Maps)

Key in the `key` query parameter. One schema can cover several endpoints of the same API. A Static Maps image is binary, so load it with `fetchProtectedUrlBinary` and show it through a `blob:` URL.

```jsonc
"allowedProtectedBackends": {
    "googleMaps": {
        "backendSchemas": [
            {
                "method": "QueryParam",
                "template": "key={{secret.token}}",
                "connection": "Http",
                "allowedUrls": [
                    "https://maps.googleapis.com/maps/api/geocode/json",
                    "https://maps.googleapis.com/maps/api/staticmap"
                ]
            }
        ]
    }
}
```

```js
const address = encodeURIComponent(settings.address)
const geo = await alleo.fetchProtectedUrlJSON('googleMaps', `https://maps.googleapis.com/maps/api/geocode/json?address=${address}`)
const { lat, lng } = geo.results[0].geometry.location

const png = await alleo.fetchProtectedUrlBinary(
    'googleMaps',
    `https://maps.googleapis.com/maps/api/staticmap?center=${lat},${lng}&zoom=14&size=640x400`,
)
this.mapImage.src = URL.createObjectURL(new Blob([png], { type: 'image/png' }))
```

### Google Sheets and Drive public files (API key)

A plain Google API key can only read files shared as "Anyone with the link". For private files, use the OAuth2 samples below.

```jsonc
"allowedProtectedBackends": {
    "googleApiKey": {
        "backendSchemas": [
            {
                "method": "QueryParam",
                "template": "key={{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://sheets.googleapis.com/v4/spreadsheets"]
            }
        ]
    }
}
```

```js
const range = encodeURIComponent('Sheet1!A1:D20')
const sheet = await alleo.fetchProtectedUrlJSON(
    'googleApiKey',
    `https://sheets.googleapis.com/v4/spreadsheets/${settings.spreadsheetId}/values/${range}`,
)
const rows = sheet.values || []
```

### Multiple schemas for one key

Use several `backendSchemas` only when the **same** credential has to be attached in different ways. Example: one Google API key, sent as a query parameter to Sheets and as a header to Gemini.

```jsonc
"allowedProtectedBackends": {
    "googleApiKey": {
        "backendSchemas": [
            {
                "method": "QueryParam",
                "template": "key={{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://sheets.googleapis.com/v4/spreadsheets"]
            },
            {
                "method": "Header",
                "template": "x-goog-api-key={{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent"]
            }
        ]
    }
}
```

---

## OAuth2 services (token exchange)

These APIs need a short-lived access token. The proxy gets it from the token endpoint with the stored credentials (`externalSecretProvider`) and injects it as `{{providerResponse}}`.

The board owner has to store a secret that contains **every property used in `bodyTemplate`**. So every provider sample below also includes a **Key to enter** JSON example. Always pass that example on to the user (in the plan and in `WIDGETHELP`), together with where each value comes from (e.g. "create an OAuth client in Google Cloud Console and generate a refresh token with the needed scope"). Keep the placeholder values; never ask for or write real ones.

### Google Drive (private files, OAuth2)

**Google's token endpoint (`oauth2.googleapis.com/token`) only accepts form-encoded bodies, which `externalSecretProvider` can't send** (JSON only - same limitation as the Microsoft identity platform below). So Drive needs a small token service run by the user's IT team: it accepts a JSON body and returns `{ "access_token": "..." }` (e.g. a small Cloud Function that does the refresh-token grant against Google and forwards the result). Explain this to the user before generating. Google access tokens live about 1 hour, so cache for less (e.g. 50 minutes).

```jsonc
"allowedProtectedBackends": {
    "googleDrive": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{providerResponse}}",
                "connection": "Http",
                "allowedUrls": ["https://www.googleapis.com/drive/v3/files"]
            }
        ],
        "externalSecretProvider": {
            "name": "Contoso Drive token service",
            "authorizationUrl": "https://auth.contoso.com/api/google-drive-token",
            "request": {
                "method": "POST",
                "headers": {},
                "contentType": "application/json",
                "bodyTemplate": {
                    "clientId": "{{secret.clientId}}",
                    "clientSecret": "{{secret.clientSecret}}",
                    "refreshToken": "{{secret.refreshToken}}"
                }
            },
            "extractResponse": {
                "source": "Body",
                "valueSelector": "access_token",
                "cache": { "ttlSeconds": 3000 }
            }
        }
    }
}
```

Key to enter (`googleDrive`; the property names follow the `bodyTemplate`, so change both together if the token service expects other fields):

```json
{ "clientId": "YOUR_CLIENT_ID.apps.googleusercontent.com", "clientSecret": "YOUR_CLIENT_SECRET", "refreshToken": "YOUR_REFRESH_TOKEN" }
```

Replace `authorizationUrl`, the `bodyTemplate` fields, and `valueSelector` with whatever the user's token service really expects and returns.

```js
/** Lists the newest files in a Drive folder. */
async listFolder(folderId) {
    const query = encodeURIComponent(`'${folderId}' in parents and trashed = false`)
    const fields = encodeURIComponent('files(id,name,mimeType,modifiedTime)')
    const result = await alleo.fetchProtectedUrlJSON(
        'googleDrive',
        `https://www.googleapis.com/drive/v3/files?q=${query}&fields=${fields}&orderBy=modifiedTime%20desc&pageSize=20`,
    )
    return result.files
}

/** Exports a Google Doc as plain text. */
async exportAsText(fileId) {
    return alleo.fetchProtectedUrlText('googleDrive', `https://www.googleapis.com/drive/v3/files/${fileId}/export?mimeType=text/plain`)
}
```

### Google Docs (OAuth2)

Same provider and the same token-service limitation as Google Drive above; only the scope (`documents.readonly` or `documents`) and the endpoints differ. The document id is dynamic, so list the static prefix.

```jsonc
"allowedProtectedBackends": {
    "googleDocs": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{providerResponse}}",
                "connection": "Http",
                "allowedUrls": ["https://docs.googleapis.com/v1/documents"]
            }
        ],
        "externalSecretProvider": {
            "name": "Contoso Docs token service",
            "authorizationUrl": "https://auth.contoso.com/api/google-docs-token",
            "request": {
                "method": "POST",
                "headers": {},
                "contentType": "application/json",
                "bodyTemplate": {
                    "clientId": "{{secret.clientId}}",
                    "clientSecret": "{{secret.clientSecret}}",
                    "refreshToken": "{{secret.refreshToken}}"
                }
            },
            "extractResponse": {
                "source": "Body",
                "valueSelector": "access_token",
                "cache": { "ttlSeconds": 3000 }
            }
        }
    }
}
```

Key to enter (`googleDocs`; same shape as Google Drive, but the refresh token must carry a Docs scope):

```json
{ "clientId": "YOUR_CLIENT_ID.apps.googleusercontent.com", "clientSecret": "YOUR_CLIENT_SECRET", "refreshToken": "YOUR_REFRESH_TOKEN" }
```

Replace `authorizationUrl`, the `bodyTemplate` fields, and `valueSelector` with whatever the user's token service really expects and returns.

```js
/** Reads the plain text of a Google Doc. */
async readDocument(documentId) {
    const doc = await alleo.fetchProtectedUrlJSON('googleDocs', `https://docs.googleapis.com/v1/documents/${documentId}`)
    return doc.body.content
        .flatMap((block) => block.paragraph?.elements || [])
        .map((element) => element.textRun?.content || '')
        .join('')
}

/** Appends text to the end of a Google Doc. */
async appendText(documentId, text) {
    await alleo.fetchProtectedUrlJSON('googleDocs', `https://docs.googleapis.com/v1/documents/${documentId}:batchUpdate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ requests: [{ insertText: { endOfSegmentLocation: {}, text } }] }),
    })
}
```

### Microsoft Teams: post to a channel (Workflows webhook)

The easiest way to post into a Teams channel. The user creates a **"Post to a channel when a webhook request is received"** workflow in Teams and copies its URL. The secret part of that URL is the `sig` query parameter:

- `allowedUrls` gets the URL **path only** (no `?…`, no `:443`).
- The other, non-secret query parameters (`api-version`, `sp`, `sv`) go into the configuration section and are added by the iframe.
- The board owner enters only the `sig` value as the key.

```jsonc
"allowedProtectedBackends": {
    "teamsWorkflow": {
        "backendSchemas": [
            {
                "method": "QueryParam",
                "template": "sig={{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://prod-00.westeurope.logic.azure.com/workflows/0123456789abcdef/triggers/manual/paths/invoke"]
            }
        ]
    }
}
```

```js
/** Posts an Adaptive Card message to the configured Teams channel. */
async postToTeams(text) {
    const url = `${settings.teamsWorkflowUrl}?api-version=${settings.teamsApiVersion}&sp=${encodeURIComponent(settings.teamsSp)}&sv=${settings.teamsSv}`
    await alleo.fetchProtectedUrlText('teamsWorkflow', url, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            type: 'message',
            attachments: [
                {
                    contentType: 'application/vnd.microsoft.card.adaptive',
                    content: { type: 'AdaptiveCard', version: '1.4', body: [{ type: 'TextBlock', text, wrap: true }] },
                },
            ],
        }),
    })
}
```

Ask the user for their real workflow URL; the host and path above are placeholders. Use `fetchProtectedUrlText` because the webhook usually answers with an empty body (`202 Accepted`).

### Microsoft Graph (Teams, Outlook, SharePoint)

Graph needs a Microsoft Entra access token. **The Microsoft token endpoint (`login.microsoftonline.com/.../oauth2/v2.0/token`) only accepts form-encoded bodies, which `externalSecretProvider` can't send** (JSON only). So Graph needs a small token service run by the user's IT team. It accepts a JSON body and returns `{ "access_token": "..." }` (e.g. an Azure Function that does the client-credentials grant). Explain this to the user before generating; if they don't have such a service, suggest the Workflows webhook above for posting messages.

```jsonc
"allowedProtectedBackends": {
    "msGraph": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{providerResponse}}",
                "connection": "Http",
                "allowedUrls": ["https://graph.microsoft.com/v1.0/teams"]
            }
        ],
        "externalSecretProvider": {
            "name": "Contoso Graph token service",
            "authorizationUrl": "https://auth.contoso.com/api/graph-token",
            "request": {
                "method": "POST",
                "headers": {},
                "contentType": "application/json",
                "bodyTemplate": { "clientId": "{{secret.clientId}}", "clientSecret": "{{secret.clientSecret}}" }
            },
            "extractResponse": {
                "source": "Body",
                "valueSelector": "access_token",
                "cache": { "ttlSeconds": 3000 }
            }
        }
    }
}
```

Key to enter (`msGraph`; the property names follow the `bodyTemplate`, so change both together if the token service expects other fields):

```json
{ "clientId": "YOUR_ENTRA_APP_CLIENT_ID", "clientSecret": "YOUR_ENTRA_APP_CLIENT_SECRET" }
```

```js
/** Lists the channels of a team (needs the Channel.ReadBasic.All application permission). */
async listChannels(teamId) {
    const result = await alleo.fetchProtectedUrlJSON('msGraph', `https://graph.microsoft.com/v1.0/teams/${teamId}/channels`)
    return result.value.map((channel) => channel.displayName)
}
```

Replace `authorizationUrl`, the `bodyTemplate` fields, and `valueSelector` with whatever the user's token service really expects and returns.

---

## Collaboration and developer tools

### Slack

Bot token (`xoxb-…`) as a bearer token. The bot must be invited to the channel.

```jsonc
"allowedProtectedBackends": {
    "slack": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://slack.com/api/chat.postMessage"]
            }
        ]
    }
}
```

```js
const result = await alleo.fetchProtectedUrlJSON('slack', 'https://slack.com/api/chat.postMessage', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json; charset=utf-8' },
    body: JSON.stringify({ channel: settings.slackChannelId, text: 'New idea from the board!' }),
})
if (!result.ok) throw new Error(`Slack error: ${result.error}`) // Slack reports errors with HTTP 200
```

### GitHub

Fine-grained personal access token as a bearer token. Limit `allowedUrls` to the repository the board app uses.

```jsonc
"allowedProtectedBackends": {
    "github": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://api.github.com/repos/my-org/my-repo/issues"]
            }
        ]
    }
}
```

```js
const issues = await alleo.fetchProtectedUrlJSON('github', 'https://api.github.com/repos/my-org/my-repo/issues?state=open&per_page=20', {
    headers: { Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2022-11-28' },
})
```

### Notion

Internal integration secret as a bearer token, plus a non-secret `Notion-Version` header from the iframe. The database must be shared with the integration.

```jsonc
"allowedProtectedBackends": {
    "notion": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://api.notion.com/v1/databases"]
            }
        ]
    }
}
```

```js
const result = await alleo.fetchProtectedUrlJSON('notion', `https://api.notion.com/v1/databases/${settings.notionDatabaseId}/query`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json', 'Notion-Version': '2022-06-28' },
    body: JSON.stringify({ page_size: 20 }),
})
```

### Airtable

Personal access token as a bearer token. Limit `allowedUrls` to the base.

```jsonc
"allowedProtectedBackends": {
    "airtable": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://api.airtable.com/v0/appXXXXXXXXXXXXXX"]
            }
        ]
    }
}
```

```js
const table = encodeURIComponent(settings.airtableTable)
const records = await alleo.fetchProtectedUrlJSON(
    'airtable',
    `https://api.airtable.com/v0/${settings.airtableBaseId}/${table}?maxRecords=50`,
)
```

### Jira Cloud (Basic auth)

Jira Cloud uses HTTP Basic auth with `email:apiToken`. The proxy can't Base64-encode, so the board owner enters the **already encoded** value (`base64("me@company.com:API_TOKEN")`). Say this clearly in `WIDGETHELP`.

```jsonc
"allowedProtectedBackends": {
    "jira": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Basic {{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://my-company.atlassian.net/rest/api/3/search/jql"]
            }
        ]
    }
}
```

```js
const jql = encodeURIComponent(`project = ${settings.jiraProject} AND statusCategory != Done ORDER BY updated DESC`)
const result = await alleo.fetchProtectedUrlJSON(
    'jira',
    `https://${settings.jiraSite}.atlassian.net/rest/api/3/search/jql?jql=${jql}&fields=summary,status&maxResults=20`,
    { headers: { Accept: 'application/json' } },
)
```

---

## Messaging, translation, and news

### SendGrid and Resend (email)

Both use a bearer key and are preferred shared keys. Pick one.

```jsonc
"allowedProtectedBackends": {
    "SendGridApiKey": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://api.sendgrid.com/v3/mail/send"]
            }
        ]
    },
    "ResendApiKey": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://api.resend.com/emails"]
            }
        ]
    }
}
```

```js
// SendGrid answers 202 with an empty body → fetchProtectedUrlText
await alleo.fetchProtectedUrlText('SendGridApiKey', 'https://api.sendgrid.com/v3/mail/send', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        personalizations: [{ to: [{ email: settings.recipient }] }],
        from: { email: settings.sender },
        subject: 'Board summary',
        content: [{ type: 'text/plain', value: summary }],
    }),
})

// Resend
await alleo.fetchProtectedUrlJSON('ResendApiKey', 'https://api.resend.com/emails', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ from: settings.sender, to: [settings.recipient], subject: 'Board summary', text: summary }),
})
```

### DeepL

Custom `Authorization` scheme. Free keys use `api-free.deepl.com`, paid keys use `api.deepl.com` - ask which one, or list both.

```jsonc
"allowedProtectedBackends": {
    "deepl": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=DeepL-Auth-Key {{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://api-free.deepl.com/v2/translate", "https://api.deepl.com/v2/translate"]
            }
        ]
    }
}
```

```js
const result = await alleo.fetchProtectedUrlJSON('deepl', `${settings.deeplHost}/v2/translate`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text: [sourceText], target_lang: settings.targetLanguage }),
})
const translated = result.translations[0].text
```

### NewsAPI

Key in the `X-Api-Key` header.

```jsonc
"allowedProtectedBackends": {
    "newsApi": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "X-Api-Key={{secret.token}}",
                "connection": "Http",
                "allowedUrls": ["https://newsapi.org/v2/top-headlines"]
            }
        ]
    }
}
```

```js
const news = await alleo.fetchProtectedUrlJSON('newsApi', `https://newsapi.org/v2/top-headlines?country=${settings.country}&pageSize=10`)
```

---

## Your own API with a username/password login

For an in-house API that issues a token from a login endpoint. The board owner stores `user` and `password`; the proxy logs in, reads `token` from the JSON response, caches it for 10 minutes, and sends it as a bearer token.

```jsonc
"allowedProtectedBackends": {
    "myBackend": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Bearer {{providerResponse}}",
                "connection": "Http",
                "allowedUrls": ["https://api.example.com/v1/reports"]
            }
        ],
        "externalSecretProvider": {
            "name": "Example login",
            "authorizationUrl": "https://auth.example.com/auth/login",
            "request": {
                "method": "POST",
                "headers": {},
                "contentType": "application/json",
                "bodyTemplate": { "user": "{{secret.user}}", "password": "{{secret.password}}" }
            },
            "extractResponse": {
                "source": "Body",
                "valueSelector": "token",
                "cache": { "ttlSeconds": 600 }
            }
        }
    }
}
```

Key to enter (`myBackend`):

```json
{ "user": "YOUR_USERNAME", "password": "YOUR_PASSWORD" }
```

```js
const reports = await alleo.fetchProtectedUrlJSON('myBackend', 'https://api.example.com/v1/reports?limit=10')
```

If the login endpoint returns the token in a response **header** instead (e.g. `X-Auth-Token`), use `"source": "Headers"` and `"valueSelector": "X-Auth-Token"`.

---

## Live connections (WebSocket)

Use `alleo.openProtectedWebSocket(keyId, url)` for services that push data over a WebSocket and need a key. The schema uses `"connection": "WebSocket"` and lists the `wss://` URL; the proxy adds the key to the handshake (as a query parameter or header), exactly as for HTTP. The returned object behaves like a browser `WebSocket`.

Rules on top of the [common rules](#common-rules-for-every-sample):

- A real `keyId` is required - there is no public (`null`) variant. Public WebSocket servers use the native `new WebSocket(url)` and need no footer entry.
- Open the socket after `await alleo.initialize()`. Reconnect from `onclose` after a delay, but **not** on close code `1008` (the board app refused the connection: feature off, URL not allowed, key missing, or a limit was hit).
- Only APIs that authenticate the **handshake** (query parameter or header) work. APIs that expect the secret inside the first message after connecting cannot be used, because the content never has the secret.
- Limits: 4 open connections per board app, outgoing messages up to 1 MB, 20 connection attempts and 500 sent messages per 10 seconds.

### Finnhub live trades

Key in the `token` query parameter. Messages are JSON.

```jsonc
"allowedProtectedBackends": {
    "finnhub": {
        "backendSchemas": [
            {
                "method": "QueryParam",
                "template": "token={{secret.token}}",
                "connection": "WebSocket",
                "allowedUrls": ["wss://ws.finnhub.io"]
            }
        ]
    }
}
```

```js
/** Streams live trades for the configured symbols. */
connectTrades() {
    this.socket = alleo.openProtectedWebSocket('finnhub', 'wss://ws.finnhub.io')
    this.socket.onopen = () => this.symbols.forEach((symbol) => this.socket.send(JSON.stringify({ type: 'subscribe', symbol })))
    this.socket.onmessage = (event) => {
        const message = JSON.parse(event.data)
        if (message.type === 'trade') this.renderTrades(message.data)
    }
    this.socket.onclose = (event) => {
        if (event.code !== 1008) setTimeout(() => this.connectTrades(), 5000)
    }
}
```

### Deepgram live transcription

Key in the `Authorization` header (`Token <key>`). Send microphone audio (from [`alleo.mic`](./LIBRARY.md#microphone-alleomic)) as binary messages; transcripts arrive as JSON. Also needs `iframeAllowMicrophone: true`.

```jsonc
"allowedProtectedBackends": {
    "deepgram": {
        "backendSchemas": [
            {
                "method": "Header",
                "template": "Authorization=Token {{secret.token}}",
                "connection": "WebSocket",
                "allowedUrls": ["wss://api.deepgram.com/v1/listen"]
            }
        ]
    }
}
```

```js
/** Streams microphone audio to Deepgram and shows the live transcript. */
startTranscription() {
    this.socket = alleo.openProtectedWebSocket('deepgram', 'wss://api.deepgram.com/v1/listen?smart_format=true')
    this.socket.onmessage = (event) => {
        const transcript = JSON.parse(event.data)?.channel?.alternatives?.[0]?.transcript
        if (transcript) this.appendTranscript(transcript)
    }
    const unsubscribeTrack = alleo.mic.onTrack((stream) => {
        this.recorder = new MediaRecorder(stream)
        this.recorder.ondataavailable = (event) => {
            if (event.data.size && this.socket.readyState === 1) this.socket.send(event.data)
        }
        this.recorder.start(250)
    })
    this.socket.onopen = () => alleo.mic.start()
    this.socket.onclose = () => {
        unsubscribeTrack()
        if (this.recorder && this.recorder.state !== 'inactive') this.recorder.stop()
        alleo.mic.stop()
    }
}
```

Keys the board owner enters after import: the plain Finnhub API key for `finnhub`, and the plain Deepgram API key for `deepgram`.

---

## Contrast: public APIs need no key

If the API needs no credential, don't create a `keyId`. Use `null` and list the domain prefix in `allowedPublicUrls`:

```jsonc
"enableBackendProxy": true,
"allowedPublicUrls": ["https://api.open-meteo.com/"]
```

```js
const weather = await alleo.fetchProtectedUrlJSON(
    null,
    `https://api.open-meteo.com/v1/forecast?latitude=${settings.latitude}&longitude=${settings.longitude}&current=temperature_2m`,
)
```

---

## Complete footer example

A board app that summarizes a private Google Doc with OpenAI and posts the result to Teams. Only the backend-related keys are shown; every other required key from AI-INSTRUCTIONS.md must still be present.

```json
{
    "enableIframeCommunication": true,
    "enableBackendProxy": true,
    "allowedProtectedBackends": {
        "googleDocs": {
            "backendSchemas": [
                {
                    "method": "Header",
                    "template": "Authorization=Bearer {{providerResponse}}",
                    "connection": "Http",
                    "allowedUrls": ["https://docs.googleapis.com/v1/documents"]
                }
            ],
            "externalSecretProvider": {
                "name": "Contoso Docs token service",
                "authorizationUrl": "https://auth.contoso.com/api/google-docs-token",
                "request": {
                    "method": "POST",
                    "headers": {},
                    "contentType": "application/json",
                    "bodyTemplate": {
                        "clientId": "{{secret.clientId}}",
                        "clientSecret": "{{secret.clientSecret}}",
                        "refreshToken": "{{secret.refreshToken}}"
                    }
                },
                "extractResponse": { "source": "Body", "valueSelector": "access_token", "cache": { "ttlSeconds": 3000 } }
            }
        },
        "AiService": {
            "backendSchemas": [
                {
                    "method": "Header",
                    "template": "Authorization=Bearer {{secret.token}}",
                    "connection": "Http",
                    "allowedUrls": ["https://api.openai.com/v1/chat/completions"]
                }
            ]
        },
        "teamsWorkflow": {
            "backendSchemas": [
                {
                    "method": "QueryParam",
                    "template": "sig={{secret.token}}",
                    "connection": "Http",
                    "allowedUrls": ["https://prod-00.westeurope.logic.azure.com/workflows/0123456789abcdef/triggers/manual/paths/invoke"]
                }
            ]
        }
    },
    "requiredAPIfunctions": ["initialize", "fetchProtectedUrlJSON", "fetchProtectedUrlText"]
}
```

Keys the board owner enters after import:

- `googleDocs` (uses `externalSecretProvider`) - a JSON key:

    ```json
    { "clientId": "YOUR_CLIENT_ID.apps.googleusercontent.com", "clientSecret": "YOUR_CLIENT_SECRET", "refreshToken": "YOUR_REFRESH_TOKEN" }
    ```

- `AiService` - the plain OpenAI API key (may already be set up by the organization).
- `teamsWorkflow` - the plain `sig` value from the workflow URL.

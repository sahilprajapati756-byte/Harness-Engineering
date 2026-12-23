# Tool catalog (Layer 2)

Options grouped by **need**. Prefer the first option that works, and suggest only what this project
needs. Prices, names and connection steps change: check the vendor's official page before you tell the
person who makes a tool, what it costs or how to connect it.

## Claude features people often don't know

Check that the feature exists in this session before you offer it; if not, use the fallback.

| Need | Feature | If it is not available |
|---|---|---|
| Show or share a page, report or prototype as a link | Artifacts | An HTML file they open in a browser |
| Look at the running app together | The built-in browser in the desktop app | They open the local address themselves |
| Work with their Drive, mail or calendar | Connectors in Claude's settings | A local folder with exported files |
| Do one kind of work expertly (slides, spreadsheets, documents, design) | A skill or plugin for it (`/plugin`) | Plain files |
| Repeat work on a schedule | Scheduled tasks (Layer 6) | Run it by hand |

## Look and feel, images, video, 3D and sound

Only for projects where this is part of the result: games, films, product pages, branding.

| Option | When it fits | Typical limits |
|---|---|---|
| Plain HTML, CSS and SVG made by Claude | Icons, charts, simple illustrations and animations. Often enough | none needed |
| Figma via its official connector | A designer works there, or a design already exists | read; ask before changing files |
| An image or video generation service with a connector (for example Higgsfield) | Realistic images, clips or animated scenes | usually paid per generation: show the cost and ask every time |
| Blender with an MCP server | 3D models, scenes, motion for games or films | check who makes the server; work on copies |
| A voice or music service with a connector (for example ElevenLabs) | Voice-over, sound effects | as above; never copy a real person's voice without their consent |

## Files arrive somewhere

| Option | When it fits | Connect | Typical limits |
|---|---|---|---|
| A local folder in the project (`inbox/`) | Always works; simplest | Nothing to connect | deny `Edit(./inbox/**)` |
| Synced cloud folder (Google Drive for desktop, OneDrive, Dropbox) | Files already land in the cloud; no connector needed | Install the vendor's desktop sync app; point the harness at the synced path | deny edits to that path |
| Google Drive connector | The person cannot or will not sync | Claude settings → Connectors → Google Drive, then sign in | allow read/search; deny delete, move, share |
| SharePoint / OneDrive connector | Microsoft 365 organisation | Claude settings → Connectors (if their plan offers it) | as above |

## Email and messages

| Option | When it fits | Typical limits |
|---|---|---|
| Gmail / Outlook connector | Items arrive by email, or results go out as drafts | allow read/search; allow **create draft**; deny send, delete |
| Slack connector | Results are posted to a channel, or requests come from one | allow read in named channels; ask before posting |
| WhatsApp / SMS (via a provider's API such as Twilio or the WhatsApp Business Platform) | Customer conversations | read only for analysis; never send without a person's approval |

## Records and data

| Option | When it fits | Typical limits |
|---|---|---|
| Google Sheets / Excel files | Small structured data; owners like spreadsheets | write only to one results sheet or tab |
| Airtable / Notion / Baserow | Lightweight databases and CRMs | allow read; ask before update; deny delete |
| A SQL database (Postgres, MySQL, SQLite) via its official MCP server or CLI | Real application data | read-only database user; never production write access |
| CRM (HubSpot, Salesforce, Zoho) via official connector/MCP | Sales and admissions pipelines | read; ask before changing stage or owner; deny delete |

## Code and software projects

| Option | When it fits | Typical limits |
|---|---|---|
| git + the project's own commands (tests, lint, build) | Every build project | allow the test/lint/build commands; deny `git push --force`, deny deploy commands |
| GitHub CLI (`gh`) or GitHub MCP server | Issues, pull requests, CI results | allow read; ask before commenting, creating or merging |
| Browser automation (e.g. Playwright MCP) | Web apps that must be checked in a real browser | local/staging URLs only |
| Docker | The app runs in containers | allow `docker compose up/logs`; deny `docker system prune` |
| Hosting (Netlify, Vercel, Cloudflare and similar) via CLI or connector | Putting a site or app online | ask before every publish; the person owns the account |
| Error tracking / logs (Sentry, cloud logs) via official MCP | Debugging production issues | read only |

## Research and the web

| Option | When it fits | Typical limits |
|---|---|---|
| Built-in web search and fetch | Research, documentation lookups | deny for projects that handle personal data, so nothing leaks out |
| Documentation MCP servers (vendor docs) | Coding against fast-moving APIs | read only |

## Calendar and scheduling

| Option | When it fits | Typical limits |
|---|---|---|
| Google Calendar / Outlook connector | Booking, availability | allow read and suggest; ask before creating or changing events |

## How to choose limits quickly

1. Allow what the job reads.
2. Ask for what it writes, or allow writing only to the harness's own output location.
3. Deny what sends, deletes, moves or shares, unless the job cannot work without it.
4. Deny web access when items contain personal data.

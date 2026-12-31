# Support diagnostics guide (synthetic)

Support agents can run read-only diagnostics on a customer's workspace. Each returns a short status line. A line ending in OK means nothing unusual was found. A problem line usually includes an error code like `E-SOMETHING`.

| Check | What it shows |
|---|---|
| sso_config | SSO settings, certificate dates, identity provider clock offset |
| auth_logs | Recent sign-in and join attempts with their errors |
| export_queue | Export jobs and their state |
| render_logs | Renderer warnings and errors for exports and board loads |
| webhook_deliveries | Outgoing webhook deliveries and the receiver's responses |
| billing_ledger | Invoices, seats and charges |
| push_gateway | Mobile push deliveries per device |
| rate_limits | API request counters, hourly and per-second |
| storage_usage | File storage used |
| workspace_settings | Region, time zone, retention |
| search_index | Search index freshness and worker state |
| integrations | Connected apps and token health |

Tips
- Start with the check closest to the symptom, then widen.
- Two checks can be needed to tell similar problems apart.
- Diagnostics never change anything.

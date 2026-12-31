# Using the REST API

AcmeBoard’s REST API lets you create automations, sync data, and build custom tools around boards, cards, and comments. You can use either a personal token or a workspace token, depending on the access you need.

## Before you start

Make sure you have the right access:

- **Personal tokens** are tied to your account.
- **Workspace tokens** are tied to the workspace and are useful for shared automations.

API usage is rate-limited to **10,000 requests per hour per workspace** with a **20 requests per second burst**. If you exceed the burst limit, the API returns a **429** response with a **Retry-After** header.

## Get a token

1. Open **Profile > API** to create a **personal token**, or go to **Workspace > Security > API Tokens** for a **workspace token**.
2. Choose the token name and access scope.
3. Copy the token immediately and store it in a secure place.
4. Use the token in your API requests as directed in the API reference.

## Make your first request

1. Choose an endpoint from the AcmeBoard API reference.
2. Add your token to the request header.
3. Send the request to the AcmeBoard API.
4. Review the response body to confirm the data returned.

A typical workflow is to start by reading board data, then add updates once your integration is working.

## Common objects in the API

The API works with the same core items you see in the app:

- **Boards** contain frames, sticky notes, shapes, cards, and comments.
- **Cards** can include a title, owner, labels, and an optional due date.
- **Comments** can be attached to board content for collaboration.

If you are syncing task systems or internal tools, cards are often the best place to start.

## Use webhooks with the API

Webhooks are a good complement to API polling because they notify your service when something changes.

1. Go to **Settings > Webhooks**.
2. Add a webhook URL for your service.
3. Select the board and card events you want to receive.
4. Save the webhook settings.
5. Handle incoming events in your app and use the API to fetch any additional details you need.

If a webhook fails 50 times in a row, AcmeBoard pauses it automatically. You can resume it from **Settings > Webhooks**, and AcmeBoard replays up to 72 hours of events after resuming.

## Tips for building integrations

- Use **workspace tokens** for shared automations and server-side jobs.
- Use **personal tokens** when a workflow should act as a specific user.
- Respect the rate limits by batching requests where possible.
- Combine **webhooks** with the API for near real-time updates.

## Related integrations

AcmeBoard also connects with:

- **Slack** for notifications and unfurls
- **Jira** for two-way card sync
- **Google Drive** for file embeds
- **Microsoft Teams** for notifications

If you are planning an integration, start with a small set of board or card actions, then expand once your authentication and event handling are working well.

_Synthetic article for the DejaFix demo._

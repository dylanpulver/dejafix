# Webhooks: setup, retries and pausing

Use webhooks to send board and card events from AcmeBoard to a URL you control. This is helpful when you want another system to react to updates in real time, such as syncing data, creating tasks, or logging activity.

## What webhooks can do

AcmeBoard webhooks deliver board and card events to your endpoint as HTTP requests. You can create, manage, pause, and resume them from the workspace settings page.

Webhook delivery supports:

- Board and card event notifications
- A single destination URL per webhook
- Replay of recent events after a pause is cleared

## Set up a webhook

Only workspace owners and admins can manage webhooks.

1. Go to **Workspace > Settings > Webhooks**.
2. Select **Add webhook**.
3. Enter the **Destination URL** for your endpoint.
4. Choose the board or event scope you want to receive.
5. Save the webhook.

After you save, AcmeBoard begins sending matching events to the URL you provided.

## Understand retries

If AcmeBoard cannot deliver an event, it retries delivery automatically. Retries help when your endpoint is temporarily unavailable or returns an unsuccessful response.

Key retry behavior:

- Failed deliveries are retried automatically
- A webhook is paused after **50 failed deliveries in a row**
- When a webhook is resumed, AcmeBoard replays up to **72 hours** of events

Because replay can include a large batch of events, make sure your endpoint can handle repeated delivery and duplicate event processing if needed.

## Pause and resume a webhook

You can pause a webhook when you no longer want events sent to it, or when you want to stop delivery while you update your endpoint.

1. Go to **Workspace > Settings > Webhooks**.
2. Find the webhook you want to manage.
3. Select **Pause** to stop new deliveries.
4. When you are ready, select **Resume** from the same page.

When you resume a paused webhook, AcmeBoard replays eligible events from the previous 72 hours.

## What happens when deliveries keep failing

If the same webhook fails repeatedly, AcmeBoard pauses it automatically after 50 failed deliveries in a row. This protects the service from continuing to send requests to an endpoint that is not accepting them.

When a webhook is paused automatically:

- New deliveries stop
- The webhook remains listed on **Workspace > Settings > Webhooks**
- You can resume it after your endpoint is ready again

## Tips for reliable webhook processing

To keep deliveries smooth:

- Use a stable HTTPS endpoint
- Return a successful response promptly
- Make your handler safe for repeated events
- Monitor your endpoint logs for incoming requests

If you are testing a new integration, it can be useful to start with a narrow event scope, then expand it once you confirm your endpoint receives events correctly.

## Related integrations

If you need prebuilt connections instead of a custom endpoint, AcmeBoard also supports:

- **Slack** for notifications and unfurls
- **Jira** for two-way card sync
- **Microsoft Teams** for notifications
- **Google Drive** for embedded files

_Synthetic article for the DejaFix demo._

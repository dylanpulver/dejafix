# API Limits and Errors in AcmeBoard

AcmeBoard’s REST API lets you build automations, sync data, and connect workspace tools. This article explains the request limits you should plan for and the most common response patterns you may see when a request is rejected or delayed.

## API request limits

AcmeBoard applies limits at the workspace level.

- **10,000 requests per hour per workspace**
- **20 requests per second burst**

If you exceed either limit, the API will reject additional requests until capacity is available again.

## How to handle rate limits

When a request is throttled, AcmeBoard returns a **429** response. The response includes a **Retry-After** header that tells you how long to wait before trying again.

Use these steps to reduce the chance of hitting limits:

1. **Check your request volume** across all apps and services using the same workspace token.
2. **Add retry logic** that reads the `Retry-After` header before sending the next request.
3. **Batch non-urgent updates** instead of sending many small requests in quick succession.
4. **Spread high-volume jobs** over time so you stay under the burst limit.
5. **Use webhooks** for event-driven workflows instead of polling the API frequently.

## Common API error patterns

AcmeBoard does not use special app-specific error codes in this article. Instead, focus on the HTTP response and headers.

### 401 Unauthorized
This usually means the request was made without valid authentication. Confirm that your personal token or workspace token is present and being sent correctly.

### 403 Forbidden
This usually means the token is valid, but it does not have access to the requested workspace, board, or resource. Make sure the token belongs to a user or workspace with the right permissions.

### 404 Not Found
This means the resource does not exist or the identifier is incorrect. Double-check board IDs, card IDs, and endpoint paths.

### 429 Too Many Requests
This means the request exceeded AcmeBoard’s rate limits. Wait for the time listed in `Retry-After`, then try again.

## Working with tokens

AcmeBoard supports two token types:

- **Personal tokens**
- **Workspace tokens**

Choose the token type that matches the use case:

1. **Use a personal token** for tools that act on behalf of one user.
2. **Use a workspace token** for automations shared across a team.
3. **Rotate tokens regularly** in your own security process.
4. **Limit token access** to only the workspaces and endpoints your app needs.

## Webhooks and retries

If your integration uses webhooks, note that AcmeBoard sends board and card events to the URL you configure in **Settings > Webhooks**. A webhook is paused after **50 failed deliveries in a row**.

To recover a paused webhook:

1. Go to **Settings > Webhooks**.
2. Open the paused webhook.
3. Fix the receiving endpoint in your app.
4. Resume the webhook from the same page.

AcmeBoard can replay up to **72 hours of events** after the webhook is resumed.

## Planning for reliability

A few simple habits can keep your integration stable:

- Expect short bursts of traffic to be limited.
- Retry only when the response suggests it is safe to do so.
- Keep requests idempotent where possible.
- Monitor failed requests and webhook delivery counts.
- Prefer background sync jobs for large data sets.

If you are building a new integration, start with a small request volume, verify the responses you receive, and then scale up gradually.

_Synthetic article for the DejaFix demo._

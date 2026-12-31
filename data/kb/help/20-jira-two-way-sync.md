# Jira Two-Way Card Sync

AcmeBoard’s Jira integration keeps cards and issues aligned so teams can plan in AcmeBoard and track work in Jira. When two-way sync is enabled, updates made in either app are reflected in the other for linked items.

## What syncs

The integration is designed for card-level tracking. Common synced details include:

- Card title
- Assignee / owner
- Labels
- Due date
- Status updates
- Comments and activity tied to the linked item

Only linked cards and Jira issues participate in sync. Unlinked items stay independent.

## Before you start

To set up Jira sync, you need:

- A workspace role with permission to manage integrations
- Access to the Jira project you want to connect
- A Jira account that can authorize the connection

If your workspace uses SSO or two-step sign-in, sign in normally before starting the setup.

## Connect Jira to AcmeBoard

1. Open **Workspace > Integrations**.
2. Select **Jira**.
3. Click **Connect Jira**.
4. Sign in to Jira and approve the access request.
5. Choose the Jira site and project you want to connect.
6. Confirm the sync direction is set to **Two-way**.
7. Click **Save**.

After setup, AcmeBoard creates the link between the selected project and the board or boards you choose to sync.

## Link a card to a Jira issue

1. Open the board that contains the card.
2. Select the card.
3. In the card details panel, open **Linked issue**.
4. Click **Link to Jira issue**.
5. Search for the issue by key or title.
6. Select the issue and click **Link**.

Once linked, updates on either side begin syncing automatically.

## Keep data in sync

When a card or issue changes, the integration updates the matching fields on the other side. For example:

- Changing the card owner updates the Jira assignee
- Editing the title updates the linked issue summary
- Adjusting labels keeps both systems aligned
- Updating the due date copies the calendar date to the linked item

Due dates are stored as calendar dates and shown in the workspace time zone in AcmeBoard.

## Manage synced cards

You can review linkage status from the card details panel. If a card is no longer part of the Jira workflow, you can unlink it without deleting either item.

1. Open the card.
2. Select **Linked issue**.
3. Click **Unlink**.
4. Confirm the action.

Unlinking stops future updates between the card and the Jira issue.

## Best practices

- Use one Jira issue per AcmeBoard card for the cleanest sync behavior.
- Keep titles clear and specific so both teams can recognize the work item quickly.
- Review labels and ownership regularly if multiple teams collaborate on the same project.
- If you use board templates such as **planning** or **kanban**, set up the Jira link after the board structure is in place.

## Next steps

After Jira is connected, you can pair it with notifications in **Profile > Notifications** so teammates know when linked work changes. If your team also uses Slack or Microsoft Teams, you can combine those integrations with Jira sync to keep updates visible where work happens.

_Synthetic article for the DejaFix demo._

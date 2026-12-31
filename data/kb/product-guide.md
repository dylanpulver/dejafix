# AcmeBoard product guide (synthetic)

AcmeBoard is an online whiteboard for teams. A workspace holds boards; a board holds frames, sticky notes, shapes, cards and comments.

## Workspaces and members
- Roles: owner, admin, member, guest. Only owners and admins change workspace settings.
- Members are added by email invite from Members > Invite. Pending invites are listed under Members > Pending.
- Guests can be invited to a single board and do not take a paid seat.
- Workspace settings live under Workspace > General (name, region, time zone, data retention) and Workspace > Security (SSO, two-step sign-in, session length).
- Brand assets (logos, colours, custom fonts) live under Workspace > Brand. Boards that use a custom font keep a reference to the font file.

## Boards
- A board can hold up to 2,000 frames. Frames group content and can be presented as slides.
- Cards have a title, owner, labels and an optional due date. Due dates are stored as a calendar date and shown in the workspace time zone.
- Version history keeps 30 days of changes (365 days on Business).
- Templates: retro, roadmap, workshop, planning, brainstorm, kanban.

## Export
- Boards export to PDF and PNG from Board > Export. Exports run as background jobs; you get an email and an in-app notice when a job finishes.
- Export settings are under Board > Export > Advanced: page size, frames only or whole board, and render mode (Vector or Raster). Vector is the default and gives sharp text; Raster is a picture of each frame.
- Large exports can take several minutes.

## Sign-in and SSO
- Users sign in with email and password, Google, or the workspace's SSO (SAML 2.0 or OIDC). Common identity providers: Okta, Azure AD (Entra ID), Google Workspace, OneLogin.
- SAML settings: IdP metadata URL, signing certificate, attribute mapping, and clock tolerance (default 300 seconds).
- Two-step sign-in can be required for all members.

## Notifications
- In-app, email and mobile push notifications. Each member chooses which events notify them under Profile > Notifications.
- The mobile apps (iOS and Android) register a push token at sign-in.

## API and integrations
- REST API with personal and workspace tokens. Limits: 10,000 requests per hour per workspace and 20 requests per second burst. A 429 response includes a Retry-After header.
- Webhooks send board and card events to a URL you choose (Settings > Webhooks). A webhook is paused after 50 failed deliveries in a row; it can be resumed from the same page and replays up to 72 hours of events.
- Integrations: Slack (notifications, unfurls), Jira (two-way card sync), Google Drive (embed files), Microsoft Teams (notifications).

## Search
- Search covers board titles, frames, sticky notes, cards and comments. New content usually appears in search within a minute.

## Billing
- Plans: Free, Team (monthly or annual), Business (annual). Seats are billed per member; guests are free.
- Moving from monthly to annual applies from the change date. Invoices are under Billing > Invoices.
- Refunds are handled by the billing team.

## Storage
- Team plans include 50 GB of file storage per workspace; Business includes 1 TB.

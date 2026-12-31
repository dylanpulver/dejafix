# Set Up Two-step Sign-in

Two-step sign-in adds an extra layer of security to your AcmeBoard workspace by requiring members to verify their identity after entering their password. Workspace owners and admins can turn it on for all members.

## Before you begin

- You must be an **owner** or **admin**.
- Two-step sign-in applies at the **workspace** level.
- Members will need access to their verification method during sign-in.

## Turn on two-step sign-in

1. Open your workspace and go to **Workspace > Security**.
2. In the **Two-step sign-in** section, turn on the setting.
3. Choose whether to require two-step sign-in for **all members**.
4. Save your changes.

Once enabled, members will be prompted to complete two-step sign-in the next time they sign in.

## What members will experience

After entering their email and password, members may be asked to confirm their sign-in with an additional verification step. This depends on the workspace security settings.

If your workspace uses SSO, members will complete the sign-in flow through the configured identity provider, such as Okta or Azure AD, and may still be subject to the workspace’s security requirements.

## Manage sign-in methods

Two-step sign-in is managed alongside other workspace security settings.

1. Go to **Workspace > Security**.
2. Review the available options for:
   - **SSO**
   - **Two-step sign-in**
   - **Session length**
3. Update the settings you want to use.
4. Save your changes.

## Helpful notes

- Only **owners** and **admins** can change security settings.
- Two-step sign-in is separate from a member’s notification preferences in **Profile > Notifications**.
- If a member is having trouble signing in, confirm they are using the correct sign-in method for the workspace, such as email and password, Google, or SSO.

## Related settings

You can also manage other workspace-level settings from:

- **Workspace > General** for workspace name, region, time zone, and data retention
- **Workspace > Brand** for logos, colours, and custom fonts
- **Workspace > Security** for SSO, two-step sign-in, and session length

_Synthetic article for the DejaFix demo._

# Setting up SAML SSO with Okta

Use SAML SSO to let members sign in to AcmeBoard with Okta instead of a separate password. This setup is available to workspace owners and admins only.

## Before you begin

Make sure you have:

- Owner or admin access in AcmeBoard
- Admin access in Okta
- Your workspace’s SSO details ready

AcmeBoard supports SAML 2.0 SSO with the following configuration fields:

- IdP metadata URL
- Signing certificate
- Attribute mapping
- Clock tolerance

## Step 1: Open SSO settings in AcmeBoard

1. Sign in to AcmeBoard as an owner or admin.
2. Go to **Workspace > Security**.
3. In the **SSO** section, select **Set up SSO**.
4. Choose **SAML 2.0** as the sign-in method.

You will see the values you need to enter into Okta, as well as the fields you must later copy back into AcmeBoard.

## Step 2: Create the SAML app in Okta

1. In Okta, open your admin console.
2. Create a new SAML application for AcmeBoard.
3. Set the application sign-in method to **SAML 2.0**.
4. Paste the AcmeBoard values from **Workspace > Security** into the matching Okta fields.

Typical fields include the service provider settings and the sign-in destination used by your AcmeBoard workspace.

## Step 3: Add the IdP details to AcmeBoard

1. In Okta, locate the app’s SAML configuration.
2. Copy the **IdP metadata URL** or the equivalent metadata file details from Okta.
3. Return to AcmeBoard and go to **Workspace > Security > SSO**.
4. Paste the **IdP metadata URL** into the matching field.
5. Upload or paste the **signing certificate** from Okta.
6. Set the **attribute mapping** so AcmeBoard can identify users correctly.

For most setups, the email address should be the primary user identifier.

## Step 4: Review clock tolerance and sign-in rules

1. In **Workspace > Security > SSO**, review **clock tolerance**.
2. Leave the default value of **300 seconds** unless your identity team has a reason to change it.
3. If you want everyone to use SSO, enable the option to require SSO for members.

If you require SSO for members, users who are not covered by the SAML configuration will not be able to sign in with email and password.

## Step 5: Test the connection

1. Save your SSO settings in AcmeBoard.
2. In Okta, assign a test user to the AcmeBoard app.
3. Sign out of AcmeBoard.
4. Sign back in using the workspace SSO option.
5. Confirm the user lands in the correct workspace.

If the test succeeds, continue assigning your members in Okta and invite any remaining users from **Members > Invite** if needed.

## Manage SSO after setup

You can return to **Workspace > Security** at any time to update SAML settings, adjust the clock tolerance, or change whether SSO is required.

Other workspace settings remain separate:

- **Workspace > General** for name, region, time zone, and data retention
- **Workspace > Brand** for logos, colours, and custom fonts

## Notes on user access

- Only owners and admins can change SSO settings.
- Members added by email invite appear under **Members > Pending** until they accept.
- Guests can still be invited to a single board without taking a paid seat.

If you later add or remove users in Okta, remember to keep the AcmeBoard assignment list in sync so sign-in continues to work as expected.

_Synthetic article for the DejaFix demo._

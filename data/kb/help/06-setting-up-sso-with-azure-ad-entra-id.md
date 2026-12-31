# Setting up SSO with Azure AD (Entra ID)

AcmeBoard supports single sign-on (SSO) so members can sign in with your workspace identity provider instead of using a separate password. This article walks you through connecting **Azure AD (Entra ID)** using **SAML 2.0**.

## Before you begin

You must be an **owner** or **admin** to change workspace security settings.

Have these details ready from Azure AD:

- **IdP metadata URL**
- **Signing certificate**
- Any **attribute mapping** you want to use for user login details
- Your preferred **clock tolerance** value, if your identity team requires a custom setting

Also confirm whether you want SSO to be optional or required for members. If you require SSO, make sure all active members can access the Azure AD tenant first.

## Step 1: Open workspace security settings

1. In AcmeBoard, open the workspace menu.
2. Go to **Workspace > Security**.
3. In the **SSO** section, choose **Set up SSO**.
4. Select **SAML 2.0** as the sign-in method.
5. Choose **Azure AD (Entra ID)** as your identity provider.

## Step 2: Copy AcmeBoard details into Azure AD

In your Azure AD enterprise application, create or update the SAML configuration with the AcmeBoard service details. Use the values shown in the AcmeBoard SSO setup screen.

1. Open the AcmeBoard SSO setup panel.
2. Copy the **ACS URL** and **Entity ID** shown there.
3. Paste those values into the Azure AD SAML configuration fields.
4. Save your Azure AD application settings.

## Step 3: Add Azure AD details to AcmeBoard

Return to AcmeBoard and enter the identity provider information.

1. Go to **Workspace > Security > SSO**.
2. Paste the **IdP metadata URL** from Azure AD.
3. Upload or paste the **signing certificate**.
4. Set **Attribute mapping** so AcmeBoard can match sign-in identities to member email addresses.
5. Review the **Clock tolerance** setting. The default is **300 seconds**.
6. Save your changes.

## Step 4: Test the connection

Before you require SSO for everyone, test the setup with a trusted account.

1. In **Workspace > Security > SSO**, select **Test sign-in**.
2. Sign in with a user account that belongs to your Azure AD tenant.
3. Confirm that the user lands in the correct AcmeBoard workspace.
4. Check that the user’s display name and email are mapped correctly.

If the test sign-in succeeds, the connection is ready for rollout.

## Step 5: Require SSO for the workspace

Once you are satisfied with the test, you can make SSO mandatory.

1. Go to **Workspace > Security**.
2. Open the **SSO** section.
3. Turn on **Require SSO for all members**.
4. Save the setting.

When this is enabled, members will need to use Azure AD to sign in to AcmeBoard.

## Optional: Combine SSO with two-step sign-in

You can also require two-step sign-in for added protection.

1. Go to **Workspace > Security**.
2. In the **Two-step sign-in** section, enable the requirement for all members.
3. Save your settings.

## Next steps

After SSO is live, review member access and invite any new users from **Members > Invite**. Pending invites appear under **Members > Pending** until they are accepted. If you need to adjust workspace identity settings later, return to **Workspace > Security**.

_Synthetic article for the DejaFix demo._

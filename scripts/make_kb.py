"""Generate the synthetic AcmeBoard help center (run once; the output is committed in data/kb/help/).

A real support team's knowledge base is tens of thousands of tokens. The baseline pastes all of it into every
prompt, the usual way; the Meko run searches it and sends only the relevant passages.
"""

from pathlib import Path

from dejafix import llm

TOPICS = [
    "Getting started with your first board", "Inviting members and guests", "Roles and permissions",
    "Workspace settings: region, time zone and retention", "Setting up SAML SSO with Okta",
    "Setting up SSO with Azure AD (Entra ID)", "Two-step sign-in", "Exporting boards to PDF and PNG",
    "Export settings: page size, frames and render mode", "Brand kit: logos, colours and custom fonts",
    "Frames and presenting a board", "Cards, labels and due dates", "Calendar and timeline views",
    "Mobile apps for iOS and Android", "Notification settings", "Using the REST API", "API limits and errors",
    "Webhooks: setup, retries and pausing", "Slack integration", "Jira two-way sync",
    "Google Drive and Microsoft Teams integrations", "Search tips", "Version history and restoring a board",
    "Templates", "Plans and seats", "Changing your plan or billing cycle", "Invoices and receipts",
    "Storage limits and file uploads", "Data export and account deletion", "Accessibility and keyboard shortcuts",
]


def main():
    out = Path(__file__).resolve().parent.parent / "data" / "kb" / "help"
    out.mkdir(parents=True, exist_ok=True)
    guide = (Path(__file__).resolve().parent.parent / "data" / "kb" / "product-guide.md").read_text()
    for i, topic in enumerate(TOPICS, 1):
        p = out / f"{i:02d}-{topic.lower().replace(':', '').replace(' ', '-').replace('(', '').replace(')', '').replace(',', '')[:50]}.md"
        if p.exists():
            continue
        msg, _ = llm.chat([
            {"role": "system", "content": "You write help-center articles for AcmeBoard, a made-up online whiteboard "
             "app. Stay consistent with the product guide below. Write 450 to 600 words of Markdown with a title, "
             "short sections, and numbered steps with exact menu paths. Do not invent error codes and do not write "
             "troubleshooting for specific outages. Everything is fictional; name no real company except the named "
             "integrations (Slack, Jira, Google Drive, Microsoft Teams, Okta, Azure AD).\n\n" + guide},
            {"role": "user", "content": f"Article: {topic}"}])
        p.write_text(msg.content.strip() + "\n\n_Synthetic article for the DejaFix demo._\n")
        print("wrote", p.name)


if __name__ == "__main__":
    main()

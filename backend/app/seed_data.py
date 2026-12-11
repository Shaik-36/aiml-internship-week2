"""Labelled tickets.

TRAINING is what the classifier in triage.py learns from, and what the demo
database is filled with. HELD_OUT is never trained on. Option D measures
against HELD_OUT, which is the only honest way to find out whether the
triage is any good.

Categories: billing, access, bug, feature, howto
"""

TRAINING = [
    # billing
    ("Invoice total looks wrong", "The VAT line is counted twice on invoice 4411.", "billing"),
    ("Charged twice this month", "My card shows two identical payments on the 3rd.", "billing"),
    ("Need a VAT receipt", "Finance wants a receipt with our VAT number on it.", "billing"),
    ("Refund has not arrived", "The refund was approved nine days ago and nothing has landed.", "billing"),
    ("Upgrade changed my price", "After upgrading, the monthly amount is higher than the pricing page said.", "billing"),
    ("Cancel my subscription", "I want to stop the plan before the next renewal date.", "billing"),
    ("Card expired, payment failed", "The payment bounced and the account is now past due.", "billing"),
    ("Annual plan discount missing", "We paid yearly but were billed at the monthly rate.", "billing"),
    ("Wrong currency on the invoice", "We are billed in dollars but our contract says pounds.", "billing"),
    ("Purchase order number on invoices", "Our accounts team needs the PO number printed on every invoice.", "billing"),

    # access
    ("Cannot log in on the mobile app", "The password reset email never arrives.", "access"),
    ("Two factor codes are rejected", "The authenticator code is always wrong even after re-syncing.", "access"),
    ("Locked out after too many attempts", "The account is locked and the unlock link does nothing.", "access"),
    ("Single sign on redirect loop", "Logging in through Okta bounces between the two sites forever.", "access"),
    ("Invite link expired", "The invitation to join the workspace expired before I opened it.", "access"),
    ("Removed from my own workspace", "I was the owner and now I cannot see the workspace at all.", "access"),
    ("Password reset email in spam", "Reset mails keep landing in junk for everyone on our domain.", "access"),
    ("Need to add a teammate", "How do I give a colleague permission to view the dashboard?", "access"),
    ("Session logs me out every hour", "I have to sign in again roughly every sixty minutes.", "access"),
    ("Cannot change my email address", "The settings page rejects my new work address.", "access"),

    # bug
    ("Export to CSV is empty", "The file downloads with headers only and no rows.", "bug"),
    ("Dashboard shows a blank page", "After the update the main dashboard renders nothing at all.", "bug"),
    ("Search returns no results", "Searching for a known record finds nothing, though it exists.", "bug"),
    ("Dates are a day out", "Every timestamp displays one day earlier than it was saved.", "bug"),
    ("Upload fails over ten megabytes", "Large attachments stop at ninety nine percent and then error.", "bug"),
    ("Sorting a column crashes the page", "Clicking the amount header throws an error in the console.", "bug"),
    ("Duplicate rows after saving", "Saving once creates two identical records every time.", "bug"),
    ("Notification emails never send", "No alerts have gone out since Tuesday, the log shows no attempt.", "bug"),
    ("Filters reset when I paginate", "Moving to page two clears every filter I set.", "bug"),
    ("Mobile layout overlaps itself", "On a narrow screen the sidebar sits on top of the content.", "bug"),

    # feature
    ("Please add dark mode", "Working at night is hard on the eyes with the current theme.", "feature"),
    ("Bulk edit would save hours", "We change the same field on fifty records at a time.", "feature"),
    ("Can we get a Slack integration", "We would like new items posted into a channel automatically.", "feature"),
    ("Export to Excel as well as CSV", "Our finance team would prefer a real spreadsheet file.", "feature"),
    ("Allow custom fields", "We need to record a client reference that does not exist today.", "feature"),
    ("Saved views for the table", "It would help to store a filter set and come back to it.", "feature"),
    ("An audit trail of changes", "We need to see who changed a record and when.", "feature"),
    ("Keyboard shortcuts", "Power users would like to move around without the mouse.", "feature"),
    ("Scheduled reports by email", "Send us the weekly summary every Monday morning.", "feature"),
    ("An API for our own tooling", "We want to pull the data into our internal system.", "feature"),

    # howto
    ("How do I archive a project", "I cannot find an archive button anywhere in the interface.", "howto"),
    ("Where are the usage statistics", "I am looking for how many reports we ran last month.", "howto"),
    ("How to restore a deleted item", "Someone removed a record and we want it back.", "howto"),
    ("What do the status colours mean", "The little dots are green, amber and grey and I cannot tell why.", "howto"),
    ("How do I change the time zone", "Our team moved offices and the times are now confusing.", "howto"),
    ("Can two people edit at once", "We are not sure whether we will overwrite each other.", "howto"),
    ("How long is data kept", "Our policy needs us to know the retention period.", "howto"),
    ("Where do I find my account id", "Support asked for it and I cannot see it in settings.", "howto"),
    ("How do I rename a workspace", "The company changed name and ours is out of date.", "howto"),
    ("Is there a way to print a report", "I need a paper copy for a meeting tomorrow.", "howto"),
]

HELD_OUT = [
    ("Double payment taken in error", "Two charges for the same invoice went out on Friday.", "billing"),
    ("Receipt does not show tax", "Our accountant needs the tax broken out separately.", "billing"),
    ("Billing address is wrong", "We moved and the old address is still on every invoice.", "billing"),
    ("Downgrade did not take effect", "We chose the smaller plan but were charged the old amount.", "billing"),
    ("Credit note never issued", "You agreed a credit last month and it has not appeared.", "billing"),

    ("Magic link does nothing", "Clicking the sign in link opens a blank tab.", "access"),
    ("New starter cannot be invited", "Adding her email says the address is already in use.", "access"),
    ("Admin rights disappeared", "I could manage users yesterday and today the menu is gone.", "access"),
    ("SAML certificate rejected", "Our identity provider says the certificate does not match.", "access"),
    ("Forgot which email I signed up with", "I have two addresses and neither seems to work.", "access"),

    ("Totals do not add up", "The column sum is less than the rows above it.", "bug"),
    ("Page freezes on large accounts", "With ten thousand records the browser stops responding.", "bug"),
    ("Attachment opens as a broken file", "Downloaded images will not open in any viewer.", "bug"),
    ("Back button loses my work", "Going back clears the form I had half filled in.", "bug"),
    ("Error 500 when saving a long note", "Anything over a few thousand characters fails to save.", "bug"),

    ("Add a comment thread to records", "We discuss items over email and would rather keep it in one place.", "feature"),
    ("Two factor by text message", "Not everyone on the team wants an authenticator app.", "feature"),
    ("A mobile application", "Our field staff would use this on a phone if there were an app.", "feature"),
    ("Templates for common items", "We type the same thing every week and would like to save it.", "feature"),
    ("Webhooks when something changes", "We want our own system notified rather than polling you.", "feature"),

    ("How do I invite a guest", "A client needs to see one project and nothing else.", "howto"),
    ("Where is the export button", "I have looked on every tab and cannot find it.", "howto"),
    ("How do I turn off email alerts", "I get too many notifications during the day.", "howto"),
    ("What browsers do you support", "Our IT team only allows certain versions.", "howto"),
    ("How do I transfer ownership", "I am leaving and a colleague will take over the account.", "howto"),
]

CATEGORIES = ["billing", "access", "bug", "feature", "howto"]

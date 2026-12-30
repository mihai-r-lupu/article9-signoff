# Limits

What the service does not do, and what it does not protect against. The database's rules, the history
and the receipts are explained in [the rules](rules.md).

## The law

- Completeness is not compliance. The list of gaps is our reading of Article 9 and needs a legal expert's confirmation.
- Article 9(8) speaks of prior defined metrics and probabilistic thresholds. The service stores one number and a direction; it does not check that the number is a suitable threshold.
- Before signing, the approver gives a reason for each item set aside, such as a withdrawn test. The service checks that there is a reason, not that it is sound.
- The evidence for a test result is only a reference, such as a file name. The service does not keep the file, and does not notice if the file changes.
- The service cannot know whether a result was already known when a pass mark was typed.

## Accounts and sign-in

- An admin who creates an account sees its setup code and could use it first, then act in the person's name. The person would find they cannot choose a password. Invitations sent by email are not built.
- A forgotten password cannot be reset yet, by email or by an admin. A disabled account cannot be enabled again, and its email cannot be used for a new one.
- Roles are fixed: writer and approver on each system. There are no custom roles, no viewer role (every account reads every system of its company) and no approval in several steps.
- The sign-in limit counts the address that connects to the service. Behind a proxy every sign-in comes from the proxy's address, and the limit then holds for everyone at once. Behind a proxy you trust, start uvicorn without `--no-proxy-headers` and with `--forwarded-allow-ips` set to the proxy's address.
- Someone with many addresses gets 5 tries per email from each, every 15 minutes. Everyone behind one shared address shares its limit.
- There is no second sign-in factor.
- An email can belong to only one account in the whole service. An admin who tries to create an account with an email another company uses learns that it is taken.

## Several companies in one service

- Customers share one database. A separate database per customer, for those who need it, is not built. The database's owner and superusers are not bound by the rules.
- Record numbers are shared by all companies, so a company could estimate others' volume from the gaps between its own numbers.
- The list of signing keys is the same for every company, so it shows when the service first signed a receipt for any of them.
- The service's own database login can name any company. The service names only the company of the signed-in account or the monitoring key, but someone who holds that login could read them all.

## History and receipts

- The history check detects an edited or removed event. On its own it may not detect the newest events being removed, or someone with database administrator rights rewriting the history from any point onward with new hashes. With a receipt, the checker detects such a removal or rewrite of anything up to the receipt's last entry; after it, it does not. Someone who can write to the database can still do two things that neither detects: add false events after the receipt's last entry, if those events follow the rules; and change a version's content before it is approved, including who it says wrote each part.
- The service signs the history it holds when asked, even one already rewritten. A receipt shows what the service held at that moment.
- The service could show different customers different histories. Nothing outside it, such as a public log or a witness, would notice.
- Whoever can read the signing key file can sign receipts for any history. Keep it where the database's administrators cannot read it.
- The time on a receipt is the service's own clock; no outside time-stamp proves it.
- The hashes are computed over Python's JSON text of each entry, so the checker is written in Python and uses this repository's code.
- The history check holds every signed-off version to the sign-off rules as they are today. A later change to those rules can flag an older approval.
- The history check cannot confirm that a role was given by an admin, or to an account that was not disabled: neither is in the history.

## Versions, tests and results

- A version opened by mistake cannot be discarded. Until it is completed and approved, no other version can be opened.
- A result counts as repeated only when its value and evidence reference both match one in an earlier version. A changed number or a renamed report is not noticed.
- A withdrawn test is linked only to tests added to the same risk. A risk withdrawn and added again is listed, but not linked.

## Monitoring tools

- Anyone holding a monitoring key can send results for its system until it expires or is revoked. Requests are not signed, and how often a tool calls is not limited.
- A result measured before the newest approval but received after it is refused, as a typed run would be. A failing one that meets every other rule is kept in the history, but it opens no version: the tool has to measure again for it to count.
- A tool that sends a new result or incident while a version is in review sends it back each time, so the approval has to come between two sends.
- A version opened by a wrong result cannot be discarded. A person records a later run, and the approver accepts the failed one with a reason.
- An incident added to a version opened for another reason adds no gap. The approver sees it in the version.
- Who created or revoked a monitoring key is kept with the key, not in the tamper-evident history.
- Nobody is alerted. A version opened by monitoring shows on the list of reviews due.
- A monitoring key keeps working after the admin who created it is disabled. Revoke it separately.
- The same result sent again under a new id counts as a new result.

# Rules

Every rule the service enforces. Each one either quotes the words of Article 9 it serves, or says
that it is our own choice.

Words used here:

- **Version**: one numbered assessment of an AI system.
- **Run**: one result of a test.
- **Pass mark**: the number a result must reach, and the direction (at least, or at most).
- **Live**: not withdrawn.
- **In scope**: not marked as outside Article 9.
- **Set aside**: withdrawn, marked out of scope, changed or no longer counted, so the approver must
  accept it with a reason.
- **Event**: one entry in a system's history.

## Accounts and sign-in

Article 9 does not require any of this; a service that several people use does.

- Each person signs in with their own account: an email and a password. The password is stored
  only as an Argon2id hash.
- An admin creates an account and gets a setup code for it, valid for 7 days and usable once. The
  person uses it to choose their own password. An admin can issue a new code to an account that
  has not chosen a password yet and is not disabled.
- A new password must be hard to guess: it must get the top score, 4 out of 4, from
  [zxcvbn](https://github.com/dropbox/zxcvbn), a widely used strength estimator. The score takes the
  person's own name and email into account and looks at the first 40 characters. A password can hold
  any characters, up to 1,024, and is kept exactly as typed.
- Signing in returns a token. It ends an hour after its last use, ten hours after sign-in, at
  sign-out, at a new sign-in sent with it, or when the account is disabled. An account may be
  signed in several times at once.
- A failed sign-in gets the same answer, and takes as long, whether or not the account exists.
- After 5 failed sign-ins for one email from one address within 15 minutes, that address must
  wait to try that email again. After 20 failed sign-ins from one address within 15 minutes, for
  any emails, that address must wait. Someone signing in from another address is not affected, so
  nobody can lock the owner out from elsewhere. A wrong current password, when changing a
  password, counts the same way.
- Changing a password ends every sign-in of the account and returns a new token.
- Accounts are disabled, never deleted, so every approval keeps its approver. Nobody can disable
  their own account, and disables run one at a time, so a company always keeps an admin.
- The history records who acted, an account or a monitoring key, and its name at the time, for
  every change to a system's records. Creating or disabling accounts, creating or revoking
  monitoring keys, and changing passwords are not in it. The approval rule compares accounts, not
  names: two people called Bob are two people.

## Roles on each AI system

Article 9 does not require roles. Keeping the people who write an assessment apart from the people
who sign it off is our design choice.

- An admin records each AI system and gives people a role on it: writer or approver. Nobody can
  give themselves a role, admins included.
- A writer opens versions, changes drafts, records test runs and submits. An approver sends a
  version back or approves it. Every signed-in account can read every system of its company;
  reading needs no role.
- On one system a person is a writer or an approver, never both, and never one after having acted
  as the other. Someone who has written anything on a system can never become its approver.
  Someone who has approved or sent back a version can never become its writer. A role given by
  mistake can be changed while the person has not used it.
- The admin who records a system writes its intended purpose, so that admin can never be its
  approver.
- Each request is checked against the roles at that moment: a removed role stops working at once.
  A refusal names the role that is missing.
- Each role given, changed or removed is an event in the system's history: who did it, for whom,
  and the role before and after.
- The history check confirms that each role change was allowed when it was made, and that each
  approval came from someone who held the approver role at that moment.
- The rule that nobody approves a version they worked on stays, as a second guard.

## Customers kept apart

- Each company's data is kept apart by the database itself, not only by the service's code. Every
  record that belongs to a company carries that company, and the database refuses a link between two
  companies' records. Two tables hold no customer's records and are shared: failed sign-ins, and the
  public keys that check receipts. Some records also hold an account's number as plain data, such as
  who last wrote a text; the database does not check those, and the service writes only accounts of
  the same company there.
- The service connects as a restricted database user. It cannot skip these rules, owns no table,
  and cannot delete anything or change the history.
- The company always comes from the signed-in account or the monitoring key, never from anything a
  request says. Another company's system, version or account answers 404, exactly like one that
  does not exist.
- The operator creates each company and its first admin with a command
  ([walkthrough](walkthrough.md)), run once per company.
- The history's hash covers the company, so a system's history moved to another company is
  reported by the history check.
- The whole test suite runs the service as the restricted user, so every request in the tests goes
  through these rules; the tests' own SQL runs as the owner. One test fails if any table of a
  company's data lacks its rule, if any link could join two companies, or if the service's user
  could skip the rules, delete a row or change the history.
- The service refuses to start if its database login, or a role it can act as, could see past
  these rules: a superuser, a role that can skip row security, or the tables' owner. It checks when
  it starts, not afterwards.

## Gaps that block submission

- `no_intended_use_risk`, 9(2)(a): at least one live, in-scope risk comes from the intended use.
  "the identification and analysis of the known and the reasonably foreseeable risks that the high-risk AI system can pose to health, safety or fundamental rights when the high-risk AI system is used in accordance with its intended purpose"
- `misuse_note_empty`, 9(2)(b): the note on reasonably foreseeable misuse is filled in.
  "under conditions of reasonably foreseeable misuse"
- `risk_not_estimated`, 9(2)(b): every live, in-scope risk has a severity and a likelihood.
  "the estimation and evaluation of the risks that may emerge"
- `post_market_note_empty`, 9(2)(c): a version opened for post-market data or an incident says
  what it showed.
  "the evaluation of other risks possibly arising, based on the analysis of data gathered from the post-market monitoring system referred to in Article 72"
  Asking the same after an incident: Our design choice, not required by Article 9.
- `no_measure`, 9(2)(d): every live, in-scope risk has a live measure.
  "the adoption of appropriate and targeted risk management measures designed to address the risks identified pursuant to point (a)"
  Point (a) is about risks from the intended use. We ask for a measure for every risk, wherever it
  comes from.
- `interaction_note_empty`, 9(4): the note on interaction with the other requirements is filled in.
  "due consideration to the effects and possible interaction resulting from the combined application of the requirements set out in this Section"
- `deployer_note_empty`, 9(5): the note on the deployer and the context of use is filled in.
  "due consideration shall be given to the technical knowledge, experience, education, the training to be expected by the deployer, and the presumable context in which the system is intended to be used"
- `measure_planned`, 9(5): no live measure of an in-scope risk is still only planned.
  "The risk management measures referred to in paragraph 2, point (d), shall be such that the relevant residual risk associated with each hazard, as well as the overall residual risk of the high-risk AI systems is judged to be acceptable."
  Our reading: a measure that is not in place yet cannot be what makes that risk acceptable.
- `residual_incomplete`, 9(5): the residual risk has a severity, a likelihood and a rationale.
  "the relevant residual risk associated with each hazard"
  Recording it in these three fields: Our design choice, not required by Article 9.
- `residual_not_acceptable`, 9(5): a person has marked the residual risk acceptable.
  "the relevant residual risk associated with each hazard, as well as the overall residual risk of the high-risk AI systems is judged to be acceptable"
- `vulnerable_groups_note_empty`, 9(9): the note on persons under 18 and other vulnerable groups
  is filled in.
  "whether in view of its intended purpose the high-risk AI system is likely to have an adverse impact on persons under the age of 18 and, as appropriate, other vulnerable groups"
- `no_test_run`, 9(6): at least one live test of a live, in-scope risk has a run.
  "High-risk AI systems shall be tested for the purpose of identifying the most appropriate and targeted risk management measures."
- `test_failed`, 9(6): the deciding run of every such test meets its pass mark.
  "Testing shall ensure that high-risk AI systems perform consistently for their intended purpose and that they are in compliance with the requirements set out in this Section."
- `test_without_run`, 9(8): every such test has a run.
  "The testing of high-risk AI systems shall be performed, as appropriate, at any time throughout the development process, and, in any event, prior to their being placed on the market or put into service."

## Pass marks and runs

- A test records its metric, direction and threshold with the server's time. A run dated before
  that time is refused, and the pass mark cannot change once the test has a run. Changing it
  before then restamps the time. 9(8):
  "Testing shall be carried out against prior defined metrics and probabilistic thresholds that are appropriate to the intended purpose of the high-risk AI system."
- The server computes pass or fail. Our design choice, not required by Article 9.
- A run dated more than 60 seconds ahead of the server is refused.
  Our design choice, not required by Article 9.
- Every run is kept. The one with the latest run time decides; with equal times, the one recorded
  last. Our design choice, not required by Article 9.
- On a test copied from an approved version, a run dated at or before that approval is refused.
  The date is the one the sender gives; the service cannot check that it is true.
  Our design choice, not required by Article 9.

## Records and marks

- A risk can be marked outside Article 9 scope, with a reason. It stays visible and is copied to
  later versions; its gaps do not apply. 9(3):
  "The risks referred to in this Article shall concern only those which may be reasonably mitigated or eliminated through the development or design of the high-risk AI system, or the provision of adequate technical information."
- Tests of such a risk do not count as testing the system.
  Our design choice, not required by Article 9.
- A risk, measure or test can be withdrawn, with a reason. It stays visible, counts for nothing,
  accepts no changes and is not copied. Nothing is deleted.
  Our design choice, not required by Article 9.
- Content changes only while its version is a draft.
  Our design choice, not required by Article 9.

## Sign-off, review and history

- The service checks that the assessment is complete. It never decides that a risk is
  acceptable; a person does. 9(5): "is judged to be acceptable"
- Approval needs a written overall judgement and the statement that the overall residual risk is
  acceptable. 9(5): "the overall residual risk of the high-risk AI systems is judged to be acceptable"
- Approval sets the next review date, and due reviews can be listed. 9(2): "regular systematic review and updating"
- A new version opens for a scheduled review (9(2): "a continuous iterative process planned and run throughout the entire lifecycle")
  or for post-market data (9(2)(c), quoted above).
- A new version can also open for a substantial modification or an incident.
  Our design choice, not required by Article 9.
- Nobody approves a version they opened, submitted or changed, or in which they were the last to
  write the purpose, a note or a record, even if that was in an earlier version.
  Our design choice, not required by Article 9.
- Approval quotes a fingerprint of the content the approver read, and is refused if the content
  has changed since. Our design choice, not required by Article 9.
- Each change writes at least one event, chained to the one before by its hash. The database refuses to
  update, delete or truncate events. Our design choice, not required by Article 9.
- A system has at most one approved version and at most one version being worked on.
  Our design choice, not required by Article 9.
- Before approving, the approver accepts, each with a reason, everything set aside in the
  version: withdrawn records, risks marked outside Article 9 scope, pass marks changed from the
  earlier version, failed results that no longer count, and results repeated from an earlier
  version. Our design choice, not required by Article 9.
- A withdrawn test's entry shows its pass mark and the live tests added to the same risk in
  that version, with theirs. Our design choice, not required by Article 9.
- The history check also replays the events: each version's state must be the one its events
  lead to, and each signed-off version must meet the sign-off rules.
  Our design choice, not required by Article 9.

## Monitoring tools

A monitoring tool sends results and incidents with a key of its own. 9(2)(c):
"the evaluation of other risks possibly arising, based on the analysis of data gathered from the post-market monitoring system referred to in Article 72"

- An admin creates a key for one AI system. It is shown once, stored only as a hash, ends after
  the number of days chosen (1 to 365) and can be revoked. Any signed-in account of the company
  can list a system's keys.
- A key is not an account. It can only send results and incidents for its own system: it cannot
  read, edit, submit, approve or accept anything, and it never counts as someone who worked on a
  version. The sending routes answer 401 when the key is missing, unknown, expired or revoked.
- A result names its test by the test's id in any version of the system; the test's copy in a
  later version answers to the same id. It gives the value, when the tool measured it, and the
  tool's own id for the result.
- When the newest version is approved and none is open, a passing result is kept in the history
  only, and a failing one opens a new version for post-market data with the result in it. When a
  draft is open, the result is added to it. When a version is in review, it goes back to draft
  first, so the approver reads the result before signing.
- An incident opens a new version for an incident, or is added to the version being worked on; a
  version in review goes back to draft first. The approval's fingerprint covers the version's
  incidents. Our design choice, not required by Article 9.
- A result follows the rules of a typed run (see "Pass marks and runs"). When the newest version
  is approved and none is open, it must be dated after that approval. A result for a test that
  was withdrawn, or whose risk was withdrawn, is refused.
- A failing result refused only because it was measured before the newest approval is still kept
  in the history, so a failure the approver could not have seen is on record.
  Our design choice, not required by Article 9.
- Sent again with the same id and the same contents, a result or an incident gets the same
  answer and adds nothing. Sent again with the same id and other contents, it is refused: the
  first one stands, and the attempt is kept in the history. Our design choice, not required by
  Article 9.
- Every run shows who recorded it: the account that typed it, or the key that sent it, with the
  time it was measured and the time the service received it.
- A version opened by a key is on the list of reviews due until it is approved.

## Receipts

Our design choice, not required by Article 9.

- A receipt is a short text the service signs. It names the service, the company, the system, how many entries the system's history has and the hash of the last one, with the time. The signature is Ed25519, in the signed-note format (c2sp.org/signed-note) that Go's module checksum database uses.
- Every approval answer carries a receipt that includes the approval. A receipt can also be asked for at any time. Asking for one adds nothing to the history.
- The service signs with a key kept in a file, never in the database. It lists every key that has signed a receipt, so a receipt stays checkable after the key changes. To change the key, make a new one with the key command, point `RECEIPT_KEY_FILE` at it and restart.
- Keep each receipt, and the public key, outside the service. Save the key when you start using the service, not when you check.
- When the service's key changes, save the new public key then. `GET /receipt-keys` lists it.
- To keep an approval's receipt, save the approval's whole answer: the checker reads the receipt inside it. A receipt saved as text works too, with Windows or Unix line ends.
- To check, export the history and run the checker on your own computer with this repository's code. It needs no database and no network. It checks the signature with the key you saved, and that the receipt names that key's service and the history's system and company. The history must have at least as many entries as the receipt counts, with the same hash at that entry. Then it runs the service's own history check on the export: every entry recomputed from the first, each version's states replayed, and each signed-off version held to the sign-off rules.


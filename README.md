# article9-signoff

A backend service for documenting and signing off the risk assessments of high-risk AI systems,
following Article 9 of the EU AI Act.

It answers the questions an auditor asks: what was approved, who approved it, which test results it
rests on, and what has changed since.

> **It does not make you compliant.** The service checks that an assessment is complete. People
> decide whether the risks are acceptable. Its reading of Article 9 is ours, is not legal advice,
> and should be confirmed by a lawyer.

## How it works

A company sells an AI system that ranks job applications.

1. **Anna writes the assessment.** She lists the risks, what is done about each one, and how each
   is tested. For every test she sets the pass mark first. Once a result is in, she cannot move it to
   make the result pass.
2. **She submits it.** If something is missing, the service refuses and lists each gap, with the
   paragraph of Article 9 it comes from.
3. **Bob signs it off.** Bob is the approver and Anna is a writer, and on one AI system nobody can
   ever act as both. If the content changed after Bob read it, his approval is refused.
4. **A monitoring tool reports a problem.** Three months later a test fails in real use. The
   service opens a new version of the assessment by itself, and Anna and Bob go through it again.
5. **An auditor asks for proof.** The company shows the history and the signed receipt it kept
   from Bob's approval. A checker that runs on any computer shows whether the history up to that
   approval was changed afterwards.

## What it does

- **Numbered versions.** Each AI system has versions of its assessment: `draft`, `in_review`,
  `approved`, `superseded`. An approved version never changes; a review opens a new one.
- **A list of gaps.** A draft can be submitted only when nothing is missing.
- **Two people, always.** A writer and an approver, kept apart on each AI system for good.
- **Nothing hidden from the approver.** Withdrawn tests, changed pass marks and failed results that
  no longer count are listed, and the approver accepts each one with a written reason.
- **A history that shows tampering.** Every change to a system's records is an entry linked to the
  one before it. One request checks the whole history.
- **Signed receipts.** Kept outside the service, a receipt shows later whether the history before
  it was rewritten, even by a database administrator.
- **Several companies in one service.** The database itself keeps each company's data apart.
- **Monitoring tools.** A tool gets a key that can only send results and incidents.

## Is it ready to use?

It is an early version, and it has not been used in production yet. It is a backend with an HTTP
API; there is no screen. Read [the limits](docs/limits.md) before you rely on it.

## Run it

You need Python 3.12 and Docker.

```sh
git clone https://github.com/mihai-r-lupu/article9-signoff.git && cd article9-signoff
docker compose up -d --wait          # PostgreSQL 16; schema.sql is applied on the first start
python3.12 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

# Once: the service's own database login, which can only do what the service needs
docker compose exec db psql -U art9 -c "CREATE ROLE art9_app LOGIN PASSWORD 'art9app' IN ROLE art9_service"
export DATABASE_URL=postgresql://art9_app:art9app@localhost:5432/art9

# Once: the key that signs receipts. It prints the public key; keep a copy, the checker needs it
python -m app.receipt_key --name art9.example.com --file "$HOME/art9-receipt.key"
export RECEIPT_KEY_FILE="$HOME/art9-receipt.key"

uvicorn app.main:app --no-proxy-headers
```

The service now answers at <http://127.0.0.1:8000>, and <http://127.0.0.1:8000/docs> shows every
request it accepts. The passwords here are for trying it out; choose your own for anything else.

Next, [the walkthrough](docs/walkthrough.md) creates the first account, approves an assessment,
reports an incident and checks a receipt. It also covers using your own PostgreSQL and what to do
when port 5432 is taken.

## Documentation

- [Walkthrough](docs/walkthrough.md): from an empty service to a checked receipt
- [Rules](docs/rules.md): every rule the service enforces, with the words of Article 9 it serves
- [API](docs/api.md): every request, and what the refusals mean
- [Limits](docs/limits.md): what it does not do and does not protect against

## Tests

```sh
pip install -r requirements-dev.txt
pytest
```

The tests run against a real PostgreSQL and take ten to twenty minutes. Run them in a new terminal,
where `DATABASE_URL` is not set: they then start a PostgreSQL of their own (tried on Linux x86_64
only). To use the Docker database instead, give them its superuser:

```sh
DATABASE_URL=postgresql://art9:art9@localhost:5432/art9 pytest
```

Each test makes a schema of its own there and removes it afterwards; one login role,
`art9_test_service`, stays behind.

## The law

Article 9 of [Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/oj), the EU AI
Act, asks for a risk management system for every high-risk AI system. Regulation (EU) 2026/1744 did
not change Article 9. It moved the date these duties start to apply: 2 December 2027 for the systems
listed in Annex III, and 2 August 2028 for those covered by Annex I.

## Licence

[Apache License 2.0](LICENSE). Copyright 2026 Mihai Lupu.

# Walkthrough

From an empty service to a signed-off assessment, an incident and a checked receipt. The
company is Acme, and three people use the service:

- **Alice**, the admin, records the AI system and gives people their roles;
- **Anna**, the writer, writes the assessment;
- **Bob**, the approver, signs it off.

First start the service as the README's [Run it](../README.md#run-it) shows, and leave it running.
Open a second terminal in the project's folder and type everything below there.

## 1. Create the company and its admin

`OWNER_DATABASE_URL` is the database's owner. Only this command uses it; the service never does.

```bash
. .venv/bin/activate
export OWNER_DATABASE_URL=postgresql://art9:art9@localhost:5432/art9
python -m app.first_admin --company Acme --email alice@example.com --name Alice
```

It prints a setup code that works once, for 7 days. Alice uses it to choose her password. These
short functions save typing in the rest of the walkthrough:

```bash
URL=http://127.0.0.1:8000
PASSWORD="green kettle on the balcony"   # one password for all three, only to keep this short

send() {      # send METHOD PATH [BODY], as whoever $TOKEN belongs to
  curl -sS -X "$1" "$URL$2" -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' \
    -d "${3:-}" -w '\n'
}
field() {     # one value out of an answer, such as: field version.id
  python3 -c 'import json, sys
value = json.load(sys.stdin)
for name in sys.argv[1].split("."):
    value = value[int(name) if name.isdigit() else name]
print(value)' "$1"
}
set_up() {    # set_up EMAIL SETUP_CODE: choose the first password
  curl -sS "$URL/accounts/setup" -H 'Content-Type: application/json' \
    -d '{"email": "'"$1"'", "setup_code": "'"$2"'", "password": "'"$PASSWORD"'"}'
}
sign_in() {   # sign_in EMAIL: a token
  curl -sS "$URL/sign-in" -H 'Content-Type: application/json' \
    -d '{"email": "'"$1"'", "password": "'"$PASSWORD"'"}' | field token
}
```

Choosing a password prints nothing when it works.

```bash
set_up alice@example.com PASTE_THE_SETUP_CODE_HERE
ALICE=$(sign_in alice@example.com)
```

## 2. Record the AI system and give out the roles

```bash
TOKEN=$ALICE
SYSTEM=$(send POST /systems '{"name": "CV ranking", "intended_purpose": "Rank job applications"}' | field id)
VERSION=$(send GET /systems | field 0.versions.0.id)

ANSWER=$(send POST /accounts '{"email": "anna@example.com", "name": "Anna", "admin": false}')
ANNA_ID=$(echo "$ANSWER" | field id); set_up anna@example.com "$(echo "$ANSWER" | field setup_code)"
ANSWER=$(send POST /accounts '{"email": "bob@example.com", "name": "Bob", "admin": false}')
BOB_ID=$(echo "$ANSWER" | field id); set_up bob@example.com "$(echo "$ANSWER" | field setup_code)"

send POST /systems/$SYSTEM/roles '{"account_id": '$ANNA_ID', "role": "writer"}'
send POST /systems/$SYSTEM/roles '{"account_id": '$BOB_ID', "role": "approver"}'
ANNA=$(sign_in anna@example.com); BOB=$(sign_in bob@example.com)
```

## 3. Anna writes the assessment

She tries to submit the empty draft first. The service refuses and lists what is missing, each with
its paragraph of Article 9:

```bash
TOKEN=$ANNA
send POST /versions/$VERSION/submit | python3 -m json.tool
```

She fills in the notes, one risk, one measure against it, and one test with its pass mark: people
from different groups must be selected at similar rates, at least 0.8 to 1.

```bash
send PATCH /versions/$VERSION '{
  "misuse_note": "Recruiters may treat the ranking as a decision.",
  "interaction_note": "Logging for Article 12 adds personal data to protect under Article 10.",
  "deployer_note": "Recruiters get half a day of training and see the ranking in their own tool.",
  "vulnerable_note": "No applicants under 18. Disabled applicants may be ranked too low."}' > /dev/null
RISK=$(send POST /versions/$VERSION/risks '{
  "hazard": "Qualified applicants are ranked too low", "affects": "fundamental_rights",
  "source": "intended_use", "severity": 4, "likelihood": 3,
  "residual_severity": 2, "residual_likelihood": 2, "residual_acceptable": true,
  "rationale": "A person reviews every rejected application."}' | field id)
send POST /risks/$RISK/measures '{
  "kind": "design", "description": "Leave out data that stands in for gender or origin",
  "status": "implemented", "requirements": [10]}' > /dev/null
TEST=$(send POST /risks/$RISK/tests '{
  "metric": "selection rate ratio", "comparator": ">=", "threshold": 0.8}' | field id)
sleep 1   # a result must be later than its pass mark
send POST /tests/$TEST/runs '{
  "value": 0.86, "run_at": "'$(date -u +%Y-%m-%dT%H:%M:%SZ)'", "evidence": "bias-report-1.pdf"}' > /dev/null
send POST /versions/$VERSION/submit > /dev/null
```

## 4. Bob signs it off

He reads the version. The answer carries a fingerprint of exactly what he read, and he sends it back
with his approval. If anything had changed in between, the approval would be refused.

```bash
TOKEN=$BOB
FINGERPRINT=$(send GET /versions/$VERSION | field fingerprint)
send POST /versions/$VERSION/approve '{
  "fingerprint": "'$FINGERPRINT'",
  "overall_residual_judgement": "The remaining risk is low and every rejection is reviewed.",
  "overall_residual_acceptable": true, "next_review_date": "2030-01-15"}' > approval.json
field state < approval.json
```

It prints `approved`. Keep `approval.json` somewhere outside the service: it holds a signed receipt.

## 5. A monitoring tool reports an incident

Alice makes a key for the tool. The key can only send results and incidents, for this one system.

```bash
TOKEN=$ALICE
KEY=$(send POST /systems/$SYSTEM/monitoring-keys '{"name": "bias monitor", "days": 30}' | field key)
TOKEN=$KEY
send POST /monitoring/incidents '{
  "summary": "Complaints from rejected applicants doubled this week.", "incident_id": "ticket-1"}'
```

The answer says `opened_version`: the service opened version 2 by itself. It stays on the list of
reviews due until it is approved:

```bash
TOKEN=$ANNA
send GET /reviews/due | python3 -m json.tool
```

## 6. Check the history

Inside the service, one request checks it:

```bash
send GET /systems/$SYSTEM/history/verify
```

Outside the service, the checker needs three things: the public key saved in "Run it", the receipt
from Bob's approval, and the history exported today. It uses no network and no database.

```bash
send GET /systems/$SYSTEM/export > history.json
python -m app.check_receipt --key "PASTE_THE_PUBLIC_KEY_HERE" --receipt approval.json --history history.json
```

It answers:

```text
The history matches the receipt signed by art9.example.com at 2026-12-29T23:09:28Z: system 1, company 1, 10 entries.
2 entries came after this receipt. Only a later receipt can show they were not rewritten.
The history check found no problem.
```

If anyone had changed the history up to Bob's approval, it would say so and stop.

## Your own PostgreSQL

You can use a PostgreSQL 16 of your own instead of Docker. In the README's "Run it", leave out the two
`docker compose` commands and the `export DATABASE_URL` line, and run these instead. The user named
here must be allowed to create databases and roles, and will own the tables. Put your own user,
passwords and server in the addresses.

```bash
createdb -h localhost -U your_user art9
export OWNER_DATABASE_URL=postgresql://your_user:your_password@localhost:5432/art9
psql "$OWNER_DATABASE_URL" -f schema.sql
psql "$OWNER_DATABASE_URL" -c "CREATE ROLE art9_app LOGIN PASSWORD 'choose_a_password' IN ROLE art9_service"
export DATABASE_URL=postgresql://art9_app:choose_a_password@localhost:5432/art9
```

In step 1 above, use this `OWNER_DATABASE_URL` too.

## When port 5432 is taken

If `docker compose up` says "ports are not available", "address already in use" or "port is already
allocated", something on your computer already uses port 5432, often another PostgreSQL. Run
`export ART9_DB_PORT=55432` first, then write `localhost:55432` instead of `localhost:5432` in
`DATABASE_URL` and `OWNER_DATABASE_URL`.

## Start again from nothing

`docker compose down -v` deletes the database with everything in it.

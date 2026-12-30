# API

Every request except signing in, choosing a first password and the two monitoring requests needs a
token from `POST /sign-in`, sent as `Authorization: Bearer <token>`. The monitoring requests take a
monitoring key in the same place. With the service running, <http://127.0.0.1:8000/docs> shows every
field and its allowed values.

## Requests

| Method and path | What it does |
|---|---|
| `POST /sign-in` | Sign in (`email`, `password`); returns a token |
| `POST /sign-out` | End this token |
| `POST /accounts/setup` | Choose your first password with a setup code (`email`, `setup_code`, `password`) |
| `GET /me` | Your account |
| `POST /me/password` | Change your password (`current_password`, `new_password`); returns a new token |
| `GET /accounts` | The accounts of your company |
| `POST /accounts` | Admin: create an account (`email`, `name`, `admin`); returns its setup code |
| `POST /accounts/{id}/setup-code` | Admin: a new setup code, for an account with no password yet |
| `POST /accounts/{id}/disable` | Admin: disable an account |
| `GET /systems` | Every system of your company, with its versions and their states |
| `POST /systems` | Admin: record a system (`name`, `intended_purpose`) and open version 1 |
| `GET /systems/{id}/roles` | Who holds which role on a system |
| `POST /systems/{id}/roles` | Admin: give a person a role on a system (`account_id`, `role`: `writer` or `approver`) |
| `POST /systems/{id}/roles/{account_id}/remove` | Admin: remove a person's role on a system |
| `POST /systems/{id}/versions` | Reopen: a new draft copied from the approved version (`reason`) |
| `GET /versions/{id}` | Content, state, gaps, set-aside items, approval and fingerprint |
| `PATCH /versions/{id}` | Change the intended purpose or a note (`intended_purpose`, `misuse_note`, `interaction_note`, `deployer_note`, `vulnerable_note`, `post_market_note`) |
| `POST /versions/{id}/submit` | `draft` to `in_review` |
| `POST /versions/{id}/request-changes` | `in_review` to `draft` (`reason`) |
| `POST /versions/{id}/approve` | `in_review` to `approved` (`fingerprint`, `overall_residual_judgement`, `overall_residual_acceptable`, `next_review_date`, `accepted_set_aside`) |
| `POST /versions/{id}/risks` | Add a risk (`hazard`, `affects`, `source`; optional `severity`, `likelihood`, `residual_severity`, `residual_likelihood`, `residual_acceptable`, `rationale`) |
| `PATCH /risks/{id}` | Change a risk |
| `POST /risks/{id}/withdraw` | Withdraw a risk (`reason`) |
| `POST /risks/{id}/outside-scope` | Mark a risk outside Article 9 scope (`reason`) |
| `POST /risks/{id}/in-scope` | Remove that mark |
| `POST /risks/{id}/measures` | Add a measure (`kind`, `description`, `status`; optional `requirements`) |
| `PATCH /measures/{id}` | Change a measure |
| `POST /measures/{id}/withdraw` | Withdraw a measure (`reason`) |
| `POST /risks/{id}/tests` | Add a test with its pass mark (`metric`, `comparator`, `threshold`) |
| `PATCH /tests/{id}` | Change the pass mark, before the first run only |
| `POST /tests/{id}/withdraw` | Withdraw a test (`reason`) |
| `POST /tests/{id}/runs` | Record a run (`value`, `run_at` with a time zone, `evidence`) |
| `GET /reviews/due` | Open versions a monitoring key opened, then approved versions whose next review date is today or earlier (UTC) |
| `GET /systems/{id}/events` | The history of a system |
| `GET /systems/{id}/history/verify` | Check the history and the signed-off versions |
| `POST /systems/{id}/monitoring-keys` | Admin: a key for a monitoring tool (`name`, `days`); returns the key, shown once |
| `GET /systems/{id}/monitoring-keys` | The system's monitoring keys, never the keys themselves |
| `POST /monitoring-keys/{id}/revoke` | Admin: revoke a key |
| `POST /monitoring/results` | With a monitoring key: send a result (`test`, `value`, `measured_at`, `result_id`) |
| `POST /monitoring/incidents` | With a monitoring key: report an incident (`summary`, `incident_id`) |
| `GET /systems/{id}/receipt` | A signed receipt of the system's history as it is now |
| `GET /systems/{id}/export` | The system's history and versions, for the checker |
| `GET /receipt-keys` | Every public key that has signed receipts, and the one in use |

## Refusals

Every refusal has the shape `{"code": …, "message": …}`; a refused submit or approval for
incompleteness also lists `gaps`. An approval that does not accept every set-aside item (explained in
[the rules](rules.md)) is refused, and `missing` lists the items left out.

| Status | Meaning |
|---|---|
| 400 | The body cannot be read |
| 401 | Not signed in, a failed sign-in or setup, or a monitoring key that is unknown, expired or revoked |
| 403 | Not allowed for you: an action only an admin can do, a role you do not hold on this system, a version you worked on, or a wrong current password |
| 404 | No such record in your company |
| 409 | Not allowed as things stand, for example submitting a version that still has gaps, or changing one that is not a draft |
| 422 | Something in the request is not valid |
| 429 | Too many failed sign-ins. The `Retry-After` header says how many seconds to wait |

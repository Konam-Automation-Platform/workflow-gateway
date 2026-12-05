# Workflow Gateway: Gateway-owned Database Specification (WG-004 re-baseline)

> **Status: proposed logical specification, prepared 27 November 2026, awaiting owner review. OD-1 to OD-4 are decided by or for the owner, and OD-5 to OD-10 are provisionally decided by Claude under the owner's delegation (section 12). Revised on 3 December 2026 after the independent review in issue #54 and aligned with the Konam contract draft 0.3; this revision was self-checked and not independently re-reviewed (owner waiver).** It replaces the physical scope of the [original database specification](DATABASE_SPECIFICATION.md), which is kept as a historical, broader draft. This is a planning artefact: no schema, migration, database or hosted service exists or is authorised. Supabase and every other product remain candidates subject to [ADR-003](decisions/ADR-003-SUPABASE-DATABASE-STORAGE.md) as clarified.

## 1. Purpose and boundary

Workflow Gateway owns the customer experience, the canonical conversation and message history, UI and session state, the external edge adapters and the client for the Konam API. Konam owns platform identity, workspaces, membership, roles, entitlements, registries, routing, execution, approvals, usage and platform audit ([Technical Architecture](TECHNICAL_ARCHITECTURE.md); [Konam integration specification](https://github.com/Konam-Automation-Platform/automation-business-control-centre/blob/main/docs/CROSS_REPOSITORY_INTEGRATION_SPECIFICATION.md)).

Rules that follow:

1. **No shared database.** Gateway and Konam communicate only through the versioned Konam API.
2. **No second control plane.** Gateway stores no users, memberships, roles, workspaces, registries, routing decisions, executions, approvals, credentials, entitlements or platform audit.
3. **References, not authority.** A workspace or user identifier stored by Gateway is an opaque reference issued by Konam. It is never proof of authority.
4. **Konam state is mirrored, not owned.** Where Gateway keeps a task state, it is a display cache of what Konam last returned. Gateway never marks a task successful, failed or approved.
5. **No secrets in ordinary tables.** No API keys, refresh tokens, passwords or reusable session tokens are stored in plain form.
6. **Data minimisation.** Keep only what the experience needs, with explicit retention and deletion.

## 2. Disposition of the original specification

| Original entity group | Disposition |
|---|---|
| conversations, messages | **Kept (Gateway-owned)**, re-keyed on Konam workspace and user references |
| message_attachments | **Out of v1 scope**; future design material only (section 4.3) |
| deletion_requests, retention policy for conversation data | **Kept, narrowed** to conversation data (section 4.8) |
| data_export_jobs | **Not created in v1**; v1 exports are streamed and never stored (section 4.7) |
| idempotency_records | **Kept as a Gateway edge table** for Gateway operations only; Konam keeps its own for platform operations |
| users, organisations, memberships, invitations, workspace_settings | **Konam-owned.** Gateway keeps only opaque references |
| workflows, workflow_versions, workflow_capabilities, workflow_customer_allowlist | **Konam-owned** |
| models, model_capabilities, plugins, plugin_versions, tools, workspace_integrations, integration_tool_permissions | **Konam-owned** |
| credentials, credential_access_events | **Konam-owned.** Gateway holds no provider or integration credentials |
| routing_policies, routing_decisions | **Konam-owned** |
| executions, execution_events, execution_attempts, job_outbox, callback_receipts | **Konam-owned** |
| approval_requests, approval_decisions | **Konam-owned.** Gateway displays and forwards the user's decision |
| workspace_entitlements, usage_events, audit_logs | **Konam-owned** |

## 3. Identity and workspace references

- `user_ref`: the stable subject of the Konam-validated identity. It is a reference, not a user row. Gateway holds no password hashes and no profile data beyond display preferences.
- `workspace_ref`: the workspace resolved for the request from validated identity and verified by Konam. It is never taken from a request body, model output, tool output or callback.
- Gateway has no membership table. Every request is authenticated at the edge and the workspace context and permission are obtained from Konam as the integration specification requires. Edge checks are defence in depth only.
- Both references are stored as **opaque text, never parsed** (decision OD-4, section 12): length at most 128, a restricted character set, compared by exact match, with no meaning attached. Konam should issue non-guessable identifiers, but Gateway does not depend on their format.

## 4. Logical entities

All tables below carry `workspace_ref` (not null) unless stated. Types are logical; physical types are chosen when migrations are approved.

### 4.1 conversations

| Field | Notes |
|---|---|
| id | opaque UUID, primary key |
| workspace_ref | Konam-issued reference |
| created_by_user_ref | reference of the creating user |
| title | display text; bounded length |
| status | `active`, `archived`, `deletion_pending` |
| created_at, updated_at, archived_at | UTC |
| delete_after | nullable; set by the retention policy once decided |

**Visibility (decision OD-1, owner, 27 November 2026): conversations are private to their creator.** No workspace member, including an administrator, can read another member's conversation. Any compliance or legal-hold access must be a Konam-defined, audited process specified with the API contract.

### 4.2 messages

| Field | Notes |
|---|---|
| id | opaque UUID |
| workspace_ref, conversation_id | composite foreign key to the conversation within the same workspace |
| conversation_owner_ref | the conversation creator's `user_ref`, copied immutably from the conversation and included in the composite foreign key so a row-level policy can enforce creator-only access on messages as well |
| sequence_no | unique per conversation |
| sender_type | `user`, `assistant`, `system_notice` |
| sender_user_ref | required when `sender_type` is `user`, null otherwise (check constraint) |
| content, content_format | `text` or `markdown`; bounded size (OD-8) |
| model_label | nullable display label returned by Konam; non-authoritative |
| redaction_state | `none`, `redacted`, `deleted` |
| created_at | UTC |

Assistant and system content is untrusted and is rendered safely. Gateway is the canonical store of conversation content. Konam keeps only the minimum task context it needs.

### 4.3 Attachments (out of v1 scope; future design material only)

File attachments, attachment metadata and attachment storage are **removed from the v1 implementation scope** (OD-6). No `message_attachments` table is created, no storage bucket is provisioned, and no attachment retention, scanning or deletion path is built in v1. If attachments are later approved they need their own specification covering storage vendor, malware scanning, size and type limits, retention and deletion. Fields once sketched for this table (an opaque `file_ref` validated by Konam, display filename, media type, size, checksum) are illustrative only and are not a design commitment.

### 4.4 konam_request_links

Links a user's message to the Konam request it created.

| Field | Notes |
|---|---|
| id | opaque UUID |
| workspace_ref, conversation_id, conversation_owner_ref, user_message_id | composite foreign keys; `conversation_owner_ref` is the creator's `user_ref`, copied immutably, so policies can enforce creator-only access here too |
| konam_request_id | issued by Konam; unique per workspace |
| correlation_id | propagated across Gateway, Konam and adapters |
| idempotency_key | the key used for submission |
| submitted_by_user_ref, submitted_at | |
| last_known_state | `accepted`, `queued`, `running`, `awaiting_approval`, `succeeded`, `failed`, `cancel_requested`, `cancelled`, `timed_out` (the latest state applied) |
| last_state_version | highest `state_version` applied; the authoritative ordering value |
| last_event_sequence | highest event sequence applied; the authoritative polling position |
| last_event_cursor | the opaque cursor Konam last returned, kept as a convenience only |
| cancel_outcome | `not_requested`, `requested`, `honoured` or `too_late`, as reported by Konam |
| last_state_at | display only; **never used to decide ordering** |
| result_message_id | nullable; set when Konam returns a terminal success and its result is stored as an assistant message |

The vocabulary and rules match the Konam [Gateway API Contract](https://github.com/Konam-Automation-Platform/automation-business-control-centre/blob/main/docs/GATEWAY_API_CONTRACT.md) draft 0.3. **Application rules:** apply a Konam status only if its `state_version` is greater than `last_state_version`; terminal states are immutable and are never replaced; timestamps are never used to order updates; apply events in sequence order and ignore any sequence already applied; if a sequence is missing, re-read the status and resume after its `last_event_sequence`. When a request ends `succeeded` after a cancel, show it as completed with `cancel_outcome: too_late` and never as cancelled. This table is a display cache and is not evidence of execution.

### 4.5 idempotency_records (Gateway edge)

Fields: workspace_ref, **user_ref**, operation_scope, idempotency_key, request_digest, response_ref, created_at, expires_at. **Unique on (workspace_ref, user_ref, operation_scope, idempotency_key)**, inserted before the operation runs so two concurrent duplicates cannot both proceed (the second hits the unique constraint and receives the conflict or in-progress response).

- A stored response is **never returned to a different user**, even in the same workspace with the same key; the user is part of the key.
- The same key with a different request digest is a conflict.
- Gateway generates a fresh key for every user action and never reuses one after its record has expired.
- Gateway's records last 48 hours and Konam's reservations last at least 72 hours after an operation reaches a terminal state, so any Gateway replay falls inside Konam's window.

### 4.6 ui_preferences (and the session decision)

- `ui_preferences`: user_ref, optional workspace_ref, an allow-listed set of display settings (locale, theme, default response mode, preferred model label), updated_at. Preferences never override Konam policy, entitlement or approvals.
- `gateway_sessions`: **not part of v1** (decision OD-3, section 12). Gateway relies on short-lived tokens validated at the edge and re-validated by Konam on every operation, so there is no session table. Adding one later needs a specification amendment and owner approval.

### 4.7 Export (v1: streamed download only; no stored exports)

Decision OD-9 (section 12): **v1 offers only a synchronous export of a single conversation, generated on the fly and streamed to the requesting user's browser. Nothing is stored.** No `conversation_export_jobs` table, no export storage, no signed or pre-signed download links and no asynchronous or workspace-wide export exist in v1. Bulk, asynchronous and workspace-level exports are deferred until a provider-neutral export-storage design (storage provider, encryption, access control, expiry and deletion) is approved.

Rules for the v1 export: only the conversation's creator can export it (same checks as reading it); secrets and other users' data are never included; the number of messages exported in one call is bounded by a limit set before any pilot; creation is recorded as a structured edge log event with the correlation ID and no content.

### 4.8 conversation_deletion_requests

Fields: id, workspace_ref, scope (conversation or workspace), reason (`user_request`, `retention_expiry`, `konam_workspace_closure`), requested_by_user_ref, status, requested_at, completed_at, `konam_purge_ids` (one per purge request), and per-store evidence. Statuses: `requested`, `gateway_data_deleted`, `konam_purge_pending`, `complete`, `failed_escalated`.

**Completion rule.** A deletion is `complete` only when (1) Gateway's own rows for the conversation are deleted and (2) every linked Konam purge (`POST /v1/purge-requests`, then `GET /v1/purge-requests/{purgeId}`) reports `completed` with a `completed` or `not_found` result for every request and the evidence lists. **Acceptance of a purge request (HTTP 202) is never treated as completion.** Gateway sends one purge request per conversation, listing its linked requests (at most 100 each; larger conversations use several purge requests and all must complete).

**Failure handling.** Gateway polls each purge with backoff, retries failed or stalled purges daily, and escalates to operators after three consecutive failures (provisional), setting `failed_escalated`. The user is told the deletion is in progress, never that it is finished, until `complete`.

## 5. Relationships

- A conversation has many messages. (Attachments are out of v1 scope, so there is no attachment relationship.)
- A user message may have one konam_request_link; a successful link may reference one assistant result message.
- All relations are workspace-scoped through composite foreign keys, for example (workspace_ref, conversation_id) referencing conversations (workspace_ref, id). There are no polymorphic references in this scope, which removes the typed-reference concern raised in review item R3 for Gateway data.

## 6. Constraints and indexes

- Opaque UUID primary keys; sequential identifiers are never used as access tokens.
- Unique (conversation_id, sequence_no); unique (workspace_ref, konam_request_id); unique (workspace_ref, operation_scope, idempotency_key).
- Check constraints: `sender_type` against `sender_user_ref`; status enumerations; non-negative sizes; `expires_at` after creation.
- UTC timestamps; explicit enumerations rather than free-text statuses.
- Indexes: (workspace_ref, created_by_user_ref, updated_at) on conversations; (conversation_id, sequence_no) on messages; (workspace_ref, last_known_state) on konam_request_links for polling; expiry indexes for retention sweeps.

## 7. Tenant isolation

Application rules, for every request:

1. Authenticate at the edge and validate issuer, audience, expiry and signature.
2. Resolve the workspace reference from validated identity and Konam, never from caller-supplied fields.
3. Confirm with Konam that the principal may act in that workspace for the operation.
4. Check that every row read or written carries the same `workspace_ref` and, for conversations and everything under them, the same `user_ref` (conversations are private).
5. Apply the same checks to workers, polling jobs, exports and deletion jobs.

Database defence in depth. **Row-level security is a second line of defence, not the authorisation boundary.** Authorisation comes from Konam through the agreed identity contract plus the application checks above. RLS limits the damage of an application bug; it cannot protect against a fully compromised application, for the reason in the trust assumptions below.

- **Dedicated application role.** The backend connects as `gateway_app`, which is not the table owner and has no superuser, `BYPASSRLS`, `CREATEROLE` or `CREATEDB` attribute, no DDL rights and only the data-manipulation rights it needs on Gateway tables. A separate migration role owns the tables and is never used by the running application. `FORCE ROW LEVEL SECURITY` is set on every Gateway table so even the owner is subject to policies outside migrations.
- **No RLS-bypassing credential in the application.** The Supabase service-role key (which bypasses RLS) is never the normal application connection and never reaches a browser. If it exists at all it is reserved for owner-approved operational use outside the application.
- **Transaction-local context, reset every time.** The backend sets `workspace_ref` and `user_ref` for each transaction with a transaction-local setting (`set_config(..., is_local := true)`) after authentication and Konam authorisation. No session-level settings are used. Every data access happens inside an explicit transaction that sets the context first, and the context disappears when the transaction ends, so a pooled or reused connection cannot carry one request's identity into another. A required test proves this on a reused connection.
- **Creator-only restriction in the database.** Policies on conversations require `workspace_ref` and `created_by_user_ref` to match the transaction context, and policies on messages and request links require `workspace_ref` and `conversation_owner_ref` to match, so a member of the same workspace cannot read another member's private conversation even through an application defect.
- **Trust assumptions, stated plainly.** The backend is trusted to set the context correctly. Code that can run arbitrary SQL on the application connection can also change the context settings, so RLS does not defend against SQL injection or a fully compromised backend. Compensating controls: parameterised queries only and no SQL built from user input, the least-privilege role above, no DDL or role-change rights, monitoring of unexpected query patterns, and a future option of per-request database roles if the risk warrants it.
- **No direct browser access to the database.** On Supabase, the Data API must not expose Gateway tables, and the anonymous and authenticated roles receive no grants.
- **Verification on the real configuration is required and has not happened.** Before any pilot, the exact selected Supabase connection mode (including any pooler) and Data API settings must be tested with synthetic data against the negative tests below. No Supabase project exists yet, so this remains a gate.

### 7.1 Required negative tests

- A request in workspace A cannot read, update, delete or infer workspace B data, by any route including guessed identifiers.
- A message cannot be attached to a conversation in another workspace.
- A forged or altered workspace reference in a body, header or token claim is rejected.
- A private conversation is not readable, listable or exportable by another member of the same workspace, including an administrator.
- A stale or lower-order Konam state never overwrites a terminal state.
- A replayed submission with the same idempotency key does not create a second Konam request; the same key with different content is rejected.
- A direct database connection with the application role cannot bypass row-level security, and browser-facing roles have no access.
- Logs contain no message content or credentials.
- **Pooled connection reuse:** a transaction that sets no context sees no rows, and one request's workspace and user context never appear in the next request on the same connection.
- **Role attributes:** a catalogue check confirms the application role has no `BYPASSRLS`, superuser or owner rights, and that `FORCE ROW LEVEL SECURITY` is on for every Gateway table.
- **No bypass credential in use:** the application configuration contains no service-role or owner credential.
- **Creator-only on messages and request links:** a member who can read the workspace still cannot read another member's messages or request links, directly or through joins.
- **State and idempotency:** an update with a lower or equal `state_version` is ignored; the same idempotency key from two different users in one workspace never returns the other user's response; two concurrent submissions with one key start exactly one Konam request.
- **Export and deletion:** a non-creator cannot export a conversation; a deletion is not reported complete on a Konam 202 alone, only on a completed purge with evidence.

## 8. Reliability and integrity

- Submission to Konam is idempotent; a network retry cannot create a second consequential request.
- If Konam is unavailable, Gateway shows an explicit unavailable state and does not fall back to an ungoverned path.
- Duplicate and out-of-order event delivery is tolerated when mirroring Konam state, using `state_version` and event sequence numbers, never timestamps.
- Cancellation outcomes are shown honestly: an action that completed before a cancel took effect is shown as completed with `too_late`, never as cancelled.
- A deletion is reported complete only on Konam's completion evidence (section 4.8).
- Conversation operations are audited at the edge through structured logs with correlation IDs. Gateway keeps no platform audit store; Konam owns authoritative audit.

## 9. Data classification and retention (owner-approved defaults)

The durations below were **approved by the owner on 27 November 2026 (OD-2)** as the Gateway defaults. They are not legal advice and no jurisdiction or customer obligation has been confirmed, so they must be re-checked against legal and customer requirements before a pilot. Organisation workspaces may need different periods, to be set through Konam policy (OD-7). Indefinite retention is not assumed acceptable.

| Data | Examples | Approved default | Notes |
|---|---|---|---|
| Conversation content | messages and results | **12 months after last activity**, then `deletion_pending` with 30 days' notice and an export offer. Users can delete or export at any time; a deletion request completes within 30 days | Balances usefulness against data minimisation; easy to lengthen later, hard to shorten after the fact |
| Attachment metadata and files | none in v1 | Not applicable: attachments are out of v1 scope | Applies only if attachments are later approved and specified |
| Request links | Konam request IDs, cached state | Deleted with the conversation | Contain no message content |
| Idempotency records | digests, references | **48 hours** after creation | Must outlast any client retry window |
| Sessions | none in v1 | Not applicable | Token lifetime is set by Konam's flow; recommend it be short |
| UI preferences | display settings | Kept while the Konam account is active; deleted within 30 days of Konam's closure notice | |
| Export artefacts | none in v1 | Not applicable: v1 exports are streamed to the user and never stored | Stored exports need a separate approved design (OD-9) |
| Logs and traces | structured edge logs | **30 days**, no message content or credentials | Correlation IDs only |
| Backups | database snapshots | **Window not yet fixed.** It is set when the provider and plan are chosen and must be documented before any pilot. The 7-day figure in the validation report is a vendor claim for a plan that has not been selected and must not be assumed | Deleted data may persist in backups until they expire; do not claim immediate deletion there |

**What the 12-month rule means in practice (OD-10).**
- Content can exist for **up to 13 months** after last activity: at 12 months a conversation becomes `deletion_pending`, and deletion runs after the 30-day notice unless the user acts.
- **During the notice** the user can export the conversation (the streamed v1 export) or choose **keep**, which resets the last-activity clock and cancels the pending deletion.
- **Notice delivery:** an in-app notice at the user's next sign-in, plus a message through Konam's notification channel if one exists. Gateway sends no email itself.
- **Failed deletion** is retried daily and escalated to operators after three consecutive failures (provisional); the user is never told a failed deletion is complete.
- **Organisation workspaces:** Konam policy may **shorten** retention for a workspace but may not extend it beyond the owner-approved maximum without owner approval. Conversations are workspace-scoped, so the workspace's policy governs them; a user cannot extend it.
- **Backups:** deleted data may persist in backups until they expire, and the window is not assumed (see the table).

Deletion must identify every copy: relational rows, object storage, caches, derived summaries, logs and backups, plus the coordinated deletion of Konam-held task context (OD-7). Completion is claimed only when each applicable store has an evidenced result. Provider-side deletion is not promised without evidence.

## 10. Migration, backup and recovery (future requirements)

No migration is created by this document. When implementation is separately approved:

- Use ordered, reviewed, immutable migration files; test them only against disposable databases in CI before any shared environment.
- Hosted migrations need explicit owner approval; separate schema change from backfill and destructive cleanup.
- Use synthetic seed data only.
- Backups are encrypted, access-controlled and restore-tested; recovery objectives are set before a pilot.
- After every migration, verify grants, row-level security, constraints and the negative tests in section 7.1.

## 11. Threat-model mapping

The controls here address cross-workspace access, forged workspace context, replay and duplicate submission, leakage of content into logs, direct database exposure, stale-state tampering and untrusted model content. The explicit mapping of these controls to threat identifiers, with control ownership (Gateway, Konam, shared or deferred), is in section 13 of the [Security Threat Model](SECURITY_THREAT_MODEL.md).

## 12. Decisions and open decisions

### Decided (27 November 2026)

- **OD-1 Conversation visibility: private to the creator.** Owner decision. Consequence: no administrator read access to other members' conversations; any compliance or legal-hold access is a Konam-defined, audited process to be specified with the API contract.
- **OD-3 Session model: short-lived validated tokens, no `gateway_sessions` table in v1.** Decided by Claude under the owner's delegation ("choose the best for me"). Reasons: Konam is the authoritative identity layer, so a Gateway session store would duplicate session authority, add a secret-bearing table and complicate revocation; Konam re-validates the token on every operation, so revocation takes effect without a Gateway-side list. Revisit only if the identity flow chosen by Konam cannot support this; that needs an amendment and owner approval.
- **OD-4 Reference format: opaque text, never parsed.** Decided by Claude under the same delegation. `workspace_ref` and `user_ref` are text, at most 128 characters, from a restricted character set, compared by exact match. Reasons: no coupling to Konam's internal ID scheme, any ID type is accepted, and nothing can be inferred from an identifier. Konam is asked to issue non-guessable identifiers.

- **OD-2 Retention durations: approved as the section 9 defaults.** Owner decision, 27 November 2026; to be re-checked against legal and customer requirements before a pilot.

Items decided by delegation remain open to the owner to overrule, and OD-3 and OD-4 must still be reconciled with the Konam API contract and identity-provider decision.

### Decided by Claude under the owner's delegation (provisional, 1 December 2026)

The owner said she cannot make technical decisions and asked Claude to choose the best option. These choices are documented, reversible and open to the owner to overrule. They must be reconciled with the Konam contract work in issue P1-033.

- **OD-5 Result content: Gateway holds the canonical copy.** A successful result is stored once as an assistant message in Gateway. Proposed to Konam: keep full result content only briefly (suggested up to 7 days) for retrieval and retry, then keep metadata and hashes only. Reason: one source of truth and less duplicated personal data.
- **OD-6 Attachments: deferred past v1.** The first release is text-only chat. Reason: it avoids choosing a storage vendor, malware scanning, size and type limits and extra cost, and it removes a large attack surface. The reference field stays in the Konam contract for later.
- **OD-7 Deletion and export: Gateway-owned data only in v1.** A user's deletion removes Gateway data and asks Konam to purge the related request context (a new operation to be proposed under P1-033). Workspace closure is not automated in the pilot; closed pilot workspaces are handled manually until P1-033 defines a signal. **Legal and customer-obligation review is still needed before any pilot.**
- **OD-8 Size limits: user message at most 16,000 characters, result at most 64,000 characters.** Konam should enforce the limits and flag truncation explicitly. Reason: bounds cost, abuse and row size; consistent with the contract draft.

### Decided by Claude under the owner's delegation (provisional, 3 December 2026, after the independent review in issue #54)

- **OD-9 Export: streamed single-conversation download only in v1.** Nothing is stored, so no export storage design is needed yet; bulk and asynchronous exports are deferred until a provider-neutral storage design is approved.
- **OD-10 Retention meaning:** the 12-month default plus a 30-day notice means up to 13 months after last activity. Users can export or choose keep during the notice; failed deletion is retried and escalated; organisation policy may shorten but not extend retention beyond the approved maximum.

### Still open

- Reconciliation of OD-3 to OD-8 with the Konam contract (P1-033) and the final identity-provider choice.

## 13. Dependencies

- The Gateway-to-Konam API contract (Konam repository) fixes reference formats, error codes and the state vocabulary.
- The identity provider and token flow decision.
- ADR-003 and ADR-010 as clarified; ADR-005 conditions apply to the backend that uses this schema.

## 14. Acceptance checklist for WG-004

- [x] Gateway-owned entities are defined and the Konam-owned entities are explicitly excluded.
- [x] Identity and workspace are treated as opaque Konam references.
- [x] Isolation, row-level security and negative tests are specified.
- [x] Retention, export and deletion are specified as proposals.
- [x] Migration and recovery requirements are stated without performing them.
- [x] OD-1, OD-3 and OD-4 decided (OD-3 and OD-4 by delegation).
- [x] OD-2 retention defaults approved by the owner (27 November 2026).
- [x] OD-5 to OD-8 decided provisionally by delegation (1 December 2026); reconcile with P1-033.
- [ ] Owner review and acceptance of this re-baseline.
- [x] Threat-model mapping with control ownership added (threat model section 13).
- [x] RLS trust model, idempotency scope, state versioning, attachment and export scope, deletion evidence and retention meaning revised after the independent review (3 December 2026).
- [ ] RLS verified on the real Supabase connection and Data API configuration with synthetic data (cannot be done until a project exists and is approved).
- [ ] Independent re-review of this revision (waived by the owner on 3 December 2026; not performed).
- [x] Aligned with the Konam contract draft 0.3 (state_version, event sequence, purge requests, cancel outcome).
- [ ] The Gateway-to-Konam API contract is **approved** (it is still a draft).

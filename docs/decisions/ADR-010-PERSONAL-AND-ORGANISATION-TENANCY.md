# ADR-010: Personal and Organisation Workspace Tenancy

- **Status:** Accepted — owner-approved 27 November 2026. Boundary clarification added 27 November 2026 (owner-approved).
- **Date:** 2026-11-26
- **Deciders:** Owner (final approval); ChatGPT (architecture review)
- **Related issues:** WG-002, WG-004, WG-007, WG-023, WG-027

## Boundary clarification (27 November 2026, owner-approved)

The workspace model below (personal and organisation workspaces, several memberships per user, no user-ID-only tenancy) is unchanged. Ownership is clarified:

- **Konam is authoritative** for workspace identity and creation (including any personal workspace), membership, roles, ownership transfer, suspension and entitlements.
- Workflow Gateway treats a workspace as an **opaque reference issued by Konam**, derived from validated identity and verified by Konam, never taken from a request body or model output. Gateway-owned tenant records (conversations, messages and related data) carry that reference and are isolated by it, with row-level security as defence in depth.
- Gateway builds no workspace, organisation, membership, invitation or role tables and no workspace administration features. The membership functions in WG-027 are a Konam dependency.
- Validation-plan items about member removal, closure and ownership transfer are Konam responsibilities. Gateway's duty is to honour Konam's decision on the next request and to apply the retention and deletion behaviour in the Gateway-owned database specification.
- The shared-database-with-RLS option applies inside Gateway's own database only. No database is shared with Konam.

## Context

The product serves both individual customers and organisations. A user may work alone, belong to several organisations, or administer an organisation. Identity must not be conflated with ownership of tenant data.

## Options considered

| Option | Advantages | Disadvantages | Cost/free-tier implications | Lock-in and exit considerations |
|---|---|---|---|---|
| Gateway-owned database scoped by the Konam-issued `workspace_ref`, with RLS as defence in depth | Efficient early architecture; supports personal and organisation workspaces; standard PostgreSQL | Requires rigorous policy design and cross-tenant testing | No separate database cost per tenant; database capacity and hosting still matter | Low-to-moderate; standard relational schema is portable |
| Separate database per organisation | Stronger physical separation and independent data lifecycle | Operationally complex; migrations, backups and connections multiply | Higher infrastructure and maintenance cost | More infrastructure coupling; portable but costly to operate |
| User-owned records only, add organisations later | Simplest initial schema | Retrofitting organisation memberships and shared ownership can be disruptive | Lowest early complexity | High future schema migration cost |

## Proposed decision

Use a **workspace-based tenancy model**:
- Each user has a personal workspace, created and managed by Konam.
- An organisation workspace has members and role-based permissions that Konam holds; Gateway holds none.
- A user may belong to multiple workspaces.
- Gateway stores only the opaque `workspace_ref` and the creator's `user_ref`, both issued by Konam. Gateway-owned data is scoped by `workspace_ref`, and conversations are additionally restricted to the creator's `user_ref`. Gateway creates no `tenant_id`, membership model or role tables.
- The initial logical design may use a shared PostgreSQL database with RLS as defence in depth, subject to threat-model and RLS validation. RLS is not a duplicate platform membership system: authorisation decisions come from Konam through the agreed identity and authorisation contract.
- Keep the possibility of dedicated databases for future enterprise/data-residency needs without implementing that complexity in v1.

Do not use a user ID as the only tenant boundary. Do not assume authentication implies permission to access every workspace.

## Security, privacy and data residency

- Konam checks membership, role and workspace status on every access. Gateway authorises through the agreed Konam identity and authorisation contract and keeps no membership or role data of its own.
- RLS policies must enforce workspace boundaries for exposed data.
- User-editable profile metadata must not grant roles or privileges.
- Define organisation ownership transfer, member removal, workspace closure, data export and deletion.
- Test cross-workspace reads and writes with negative tests.
- Define retention and deletion behaviour for personal and organisation workspaces separately.

## Consequences

### Positive
- Supports the approved individual and organisational customer segments.
- A single identity can safely participate in several organisations.
- Keeps a path open for future enterprise isolation.

### Negative / trade-offs
- Requires careful workspace context handling throughout API and database layers.
- RLS and membership logic need substantial negative testing.
- Organisation lifecycle and data deletion become explicit product requirements.

### Operational implications
- WG-004 defines only the opaque `workspace_ref` and `user_ref` columns in Gateway-owned tables. Membership, roles and tenant keys belong to Konam and are not created in Gateway.
- WG-023 must verify cross-tenant isolation.
- WG-027 builds on the same membership model.

## Validation plan

1. Draw personal and organisation workspace data flows.
2. Test a user belonging to two organisations plus a personal workspace using synthetic data.
3. Define access behaviour after member removal and organisation closure.
4. Prototype RLS policies only after database implementation is approved.

## References

- https://supabase.com/docs/guides/database/postgres/row-level-security
- https://www.postgresql.org/docs/current/ddl-rowsecurity.html

## Approval record

- **ChatGPT review:** The initial review of 2026-11-26 recorded no approval. The revised M0 set was independently reviewed on 1 December 2026 (issue #54: architecture direction accepted, documents accept with changes). **No ChatGPT approval of this ADR is claimed.**
- **Owner decision:** Accepted 27 November 2026, with the boundary clarification stated under Status.

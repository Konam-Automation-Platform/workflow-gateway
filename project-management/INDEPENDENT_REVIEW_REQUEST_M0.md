# Independent Review Request: Milestone 0 Planning Set

> **Status: ready to send to ChatGPT (Chief AI Architect and Independent Reviewer), prepared 1 December 2026.** Review only: the reviewer proposes findings and does not edit the repositories. No implementation is authorised by this request.

## 1. What to review

**Workflow Gateway repository** (`Konam-Automation-Platform/workflow-gateway`, public):
- [Technical Architecture](../docs/TECHNICAL_ARCHITECTURE.md) and [ADR register](../docs/decisions/README.md) (ADR-002 accepted; ADR-003, 005, 006, 010 accepted with conditions; others proposed)
- [Gateway-owned Database Specification](../docs/GATEWAY_DATABASE_SPECIFICATION.md) (WG-004 re-baseline; the [original broader draft](../docs/DATABASE_SPECIFICATION.md) is historical)
- [Security Threat Model](../docs/SECURITY_THREAT_MODEL.md)
- [Development and Testing Standards](../docs/DEVELOPMENT_AND_TESTING_STANDARDS.md)
- [Technology Validation Report](../docs/TECHNOLOGY_VALIDATION_REPORT.md) and [Identity Provider Options](../docs/IDENTITY_PROVIDER_OPTIONS.md) with the [stopped spike record](../docs/spikes/ZITADEL_VERIFICATION_SPIKE.md)
- [First Implementation Handover](FIRST_IMPLEMENTATION_HANDOVER_PROPOSAL.md) (entry gates)

**Konam repository** (`Konam-Automation-Platform/automation-business-control-centre`, public):
- [Cross-Repository Integration Specification](https://github.com/Konam-Automation-Platform/automation-business-control-centre/blob/main/docs/CROSS_REPOSITORY_INTEGRATION_SPECIFICATION.md)
- [Gateway API Contract draft 0.1](https://github.com/Konam-Automation-Platform/automation-business-control-centre/blob/main/docs/GATEWAY_API_CONTRACT.md) and its [OpenAPI file](https://github.com/Konam-Automation-Platform/automation-business-control-centre/blob/main/schemas/gateway-api/v1/gateway-api.openapi.yaml)

## 2. Decisions that need the most scrutiny

Made by Claude under the owner's standing delegation of technical decisions, all provisional and reversible:

1. **Identity (provisional):** provider-neutral OpenID Connect with short-lived audience-restricted access tokens, no dependence on token exchange; ZITADEL shortlisted, Keycloak fallback; the spike was stopped after one of eight checks passed.
2. **Sessions (OD-3):** no server-side session table; tokens validated at the edge and re-validated by Konam on every call.
3. **References (OD-4):** workspace and user references stored as opaque text, never parsed.
4. **Results (OD-5):** Gateway holds the canonical copy; Konam keeps full content only briefly (suggested up to 7 days).
5. **Attachments (OD-6):** deferred past v1; text-only.
6. **Deletion and export (OD-7):** Gateway data only in v1, plus a Konam purge operation; workspace closure manual in the pilot.
7. **Limits (OD-8):** 16,000-character messages, 64,000-character results, 256 KiB requests.
8. **Privacy (OD-1, owner decision):** conversations are private to their creator, with no administrator read access.
9. **Retention (OD-2, owner-approved):** 12 months after last activity with 30 days' notice, 48-hour idempotency records, 30-day logs.

## 3. Specific questions

1. **Boundary:** does anything in the Gateway documents still imply Gateway owns identity, workspaces, registries, routing, execution, approvals, credentials, entitlements or platform audit?
2. **Threat model mapping:** map each control in the Gateway database specification and the contract to the threat model, and list threats without a control.
3. **Isolation design:** is row-level security keyed to per-transaction settings, with a non-owner application role and no browser access to the database, sufficient? Check the Supabase-specific exposure points.
4. **Idempotency and state:** are the idempotency key scope, request-link cache and monotonic state rule enough to prevent duplicate consequential requests and state regression?
5. **Contract:** review the 404-for-other-workspaces rule, server-directed polling, the purge operation, error mapping and the compatibility declaration against the integration specification.
6. **Privacy default:** the private-conversation default removes administrator access. Does that create a compliance or support gap, and what Konam-defined audited process should exist?
7. **Identity without token exchange:** are there gaps in meeting the delegated-identity requirement with the user's own access token, including how Gateway-originated calls are distinguished in audit?
8. **Retention and deletion:** flag legal and operational gaps. A legal review is still required and has not been done.
9. **Consistency:** find contradictions between documents, ADR statuses, issue texts and gates.
10. **Readiness:** are WG-002, WG-003, WG-004 and WG-005 acceptable as written, and what must change before the first code batch?

## 4. Known unverified items

Provider behaviour for audience control, client identification, refresh tokens, revocation and daily-active-user counting; LangGraph (ADR-008) is not validated; FastAPI was reviewed from documentation only; no legal review of retention or deletion; data-location expectations are unconfirmed.

## 5. Requested output

Findings grouped by severity (blocking, important, minor), each with the document, the issue and a recommended change; a clear accept, accept with changes or reject for WG-002, WG-003, WG-004 and WG-005; and any new open decisions for the owner. Do not change repositories. Changes are made by Claude through reviewed pull requests with the owner's approval.

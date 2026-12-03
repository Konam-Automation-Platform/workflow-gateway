# ADR-005: FastAPI as the Backend Framework Candidate

- **Status:** Accepted — owner-approved 27 November 2026, with conditions: pin an exact FastAPI version (no ranges), read release notes before each upgrade, rely on contract tests, and confirm licence and security-reporting process when scaffolding (see the [Technology Validation Report](../TECHNOLOGY_VALIDATION_REPORT.md)). Scope is the Gateway application backend only; Konam-owned platform services are outside this decision.
- **Date:** 2026-11-26
- **Deciders:** Owner (final approval); ChatGPT (architecture review)
- **Related issues:** WG-002, WG-005, WG-008. WG-009, WG-010 and WG-015 are Konam dependencies under the boundary classification in issue #54.

## Context

The Workflow Gateway backend needs an API for edge authentication and token validation, validation of requests against Gateway-owned data, conversation and message management, a client for the versioned Konam API, and the external REST and MCP adapters. Orchestration, routing, workflow and model-provider adapters, credentials, approvals and platform audit are **Konam responsibilities** and are not part of this decision. The framework itself should not dictate hosting or database choices.

## Options considered

| Option | Advantages | Disadvantages | Cost/free-tier implications | Lock-in and exit considerations |
|---|---|---|---|---|
| FastAPI | Python ASGI framework, typed request/response models, OpenAPI support and async support | Requires disciplined architecture for background jobs, dependency management and security | Framework has no hosting fee; compute and managed services remain separate costs | Low lock-in; standard Python and HTTP interfaces |
| Django + Django REST Framework | Mature batteries-included framework, ORM and admin | More framework surface than needed for a focused API/orchestration service | Framework is free; hosting costs remain | Low-to-moderate framework coupling; portable relational data |
| Node.js API framework | One language across Next.js and API; broad ecosystem | AI/data integrations may be less convenient for Python-first orchestration | Frameworks are generally free; hosting costs remain | Low-to-moderate; depends on chosen framework and libraries |

## Proposed decision

Retain FastAPI as the **preferred backend framework candidate**. Keep business rules in explicit service modules, use typed request/response contracts, and do not place long-running jobs inside ordinary HTTP request lifetimes.

## Security, privacy and data residency

- Authentication and authorisation must be verified server-side.
- Validate every input and enforce workspace/tenant scope at service boundaries.
- Gateway holds no model-provider or workflow-engine credentials; tokens and message content stay out of logs.
- Apply request size limits, rate limits, timeouts and outbound network restrictions.
- Gateway needs no durable job worker in v1 because execution is Konam's; any Gateway background work, such as retention sweeps, runs as a separate scheduled process.

## Consequences

### Positive
- Strong fit for Python AI and integration libraries.
- Standard HTTP/OpenAPI contracts support external workflow clients.
- Hosting can be changed independently of the framework.

### Negative / trade-offs
- Requires deliberate choices for ORM, migrations, job queues, sessions and background workers.
- Async syntax alone does not provide durable job execution or recovery.

### Operational implications
- Pin dependencies and commit lockfiles.
- Select a test strategy and application structure in WG-005.
- Keep framework-specific objects out of domain contracts where practical.

## Validation plan

1. Build a small synthetic API proof of concept only after implementation is separately approved.
2. Test authentication middleware, request validation, OpenAPI generation and async Konam client calls.
3. Test graceful shutdown and scheduled retention sweeps.
4. Compare FastAPI with Django REST Framework against the actual initial feature set.

## References

- https://fastapi.tiangolo.com/deployment/
- https://fastapi.tiangolo.com/deployment/concepts/
- https://fastapi.tiangolo.com/deployment/manually/

## Approval record

- **ChatGPT review:** The initial review of 2026-11-26 recorded no approval. The revised M0 set was independently reviewed on 1 December 2026 (issue #54: architecture direction accepted, documents accept with changes). **No ChatGPT approval of this ADR is claimed.**
- **Owner decision:** Accepted 27 November 2026, with the conditions stated under Status.

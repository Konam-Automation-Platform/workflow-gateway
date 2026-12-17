# Inherited KONAM and KAP Policies

**Project:** Workflow Gateway  
**Repository:** https://github.com/Konam-Automation-Platform/workflow-gateway  
**Parent structure:** Konam Automation Platform (KAP)  
**Project status:** Planning and foundation; no production application or hosted service.

This file records the policy inheritance chain. Parent repositories remain authoritative; this file does not duplicate their policy text or grant execution authority.

## Governance hierarchy

Applicable law, binding contracts and legal instruments take precedence where required, followed by KONAM parent governance, KAP structure governance and project-level implementation. Lower levels may add stricter controls but must not weaken higher-level requirements. Pause and escalate conflicts or uncertain authority.

## KONAM parent policies

| Policy ID | Authoritative source |
|---|---|
| KONAM-CHARTER-001 | [Group Charter](https://github.com/Konam-Solutions/konam/blob/main/governance/GROUP_CHARTER.md) |
| KONAM-POL-001 | [Global Principles](https://github.com/Konam-Solutions/konam/blob/main/governance/GLOBAL_PRINCIPLES.md) |
| KONAM-GOV-002 | [Policy Inheritance Model](https://github.com/Konam-Solutions/konam/blob/main/governance/POLICY_INHERITANCE_MODEL.md) |
| KONAM-POL-002 | [Group Governance Policy](https://github.com/Konam-Solutions/konam/blob/main/governance/GROUP_GOVERNANCE_POLICY.md) |
| KONAM-GOV-003 | [Delegation and Authority](https://github.com/Konam-Solutions/konam/blob/main/governance/DELEGATION_AND_AUTHORITY.md) |
| Register | [KONAM Policy Register](https://github.com/Konam-Solutions/konam/blob/main/governance/POLICY_REGISTER.md) |

## KAP structure policies

- [KAP Structure Governance](https://github.com/Konam-Automation-Platform/automation-business-control-centre/blob/main/docs/governance/STRUCTURE_GOVERNANCE.md)
- [KAP Inherited Policies](https://github.com/Konam-Automation-Platform/automation-business-control-centre/blob/main/docs/governance/INHERITED_POLICIES.md)

## Project-specific implementation

- **Purpose:** Customer-facing conversational gateway into the Konam Automation Platform, connecting model-agnostic AI, authorised tools and governed workflows.
- **Scope:** Specification, architecture, issues and future implementation for the Gateway interface and its integration with the KAP capability router. The router, policy enforcement and execution controls remain authoritative platform components.
- **Data:** Customer prompts, documents and connected-service data may be confidential or personal. Minimize retention; disclose the data path and recipient before external processing; apply tenant isolation and access control.
- **Controls:** Never bypass KAP permissions, tenant entitlements, approvals or emergency stop. Treat prompts, retrieved content and tool outputs as untrusted. No autonomous production execution, external data sharing, paid API commitments or workflow activation without explicit authorization. Distinguish AI reasoning from workflow execution and log material actions.
- **Dependencies:** Depends on KAP orchestration, capability registry, identity/tenant policy, tool registry, audit and approval services. Specify and test these dependencies before implementation or activation.

## Maintenance and exceptions

Review these references when parent policies change. Record the versions reviewed and local evidence in `PROJECT_GOVERNANCE.md`. A project cannot waive law or higher-level policy. Exceptions require documented scope, rationale, risk treatment, compensating controls, authorized approval, expiry and review.

## Unassigned matters

Project owner, formal approval roles, standing agent permission level, financial thresholds and review cadence remain unassigned unless separately approved and recorded. Do not infer them from repository access or this document.


## KAP structure policies

This project also inherits the following KAP structure-level governance documents:

| Policy ID | Version | Authoritative source |
|---|---:|---|
| KAP-GOV-001 | 1.0 | [KAP Inherited Policies](https://github.com/Konam-Automation-Platform/automation-business-control-centre/blob/main/docs/governance/INHERITED_POLICIES.md) |
| KAP-GOV-002 | 1.0 | [KAP Structure Governance](https://github.com/Konam-Automation-Platform/automation-business-control-centre/blob/main/docs/governance/STRUCTURE_GOVERNANCE.md) |

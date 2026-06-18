# Skill: Manufacturing Domain

**When to load:** when the requirement or domain is manufacturing / shop-floor / ERP-MES (used by both requirement analysis and test design). Pair with `skill_global.md`.

**Purpose:** Domain conventions for manufacturing systems.

> Template — refine with your real manufacturing context, systems, and house style.

## Context (typical systems & areas)
- **ERP** (e.g. SAP S/4HANA): purchase orders, production orders, BOM, inventory, goods receipt/issue.
- **MES** (Manufacturing Execution): work orders, routing/operations, shop-floor data collection, OEE.
- **Quality**: inspection plans, quality notifications, batch/lot release, non-conformance.
- **Traceability**: batch/lot/serial genealogy, material traceability.
- Compliance: ISO 9001, GMP/GxP, audit trails, e-signatures.

## Common flows
- Create / release a **production (work) order**; confirm operations; record yield & scrap.
- **Goods movement**: receipt, issue to order, transfer posting.
- **Quality inspection**: record results, usage decision (accept/reject), batch release.
- **Traceability** query: trace a batch forward/backward.

## For REQUIREMENT ANALYSIS — a good manufacturing story specifies
- The **process step** and the **system** (ERP vs MES vs Quality).
- **Material / batch / order** identifiers and **tolerances / specs**.
- **Equipment / line / work center** context.
- **Regulatory / audit** requirements (e-sign, audit trail) where relevant.
- **Integrations** (ERP↔MES↔Quality) and master data dependencies.

## For TEST DESIGN — manufacturing conventions
- Model end-to-end **process flows** (order → execution → quality → release).
- Strong focus on **data validation** (quantities, units, tolerances) and **state transitions** (order/batch statuses).
- Negative/edge: out-of-tolerance results, equipment downtime, partial confirmations, batch rejection, missing master data.
- Verify **audit trail / status** after each critical step.

## Don't
- Don't assume a system or field not stated in the requirement or retrieved context — flag it as a gap instead.

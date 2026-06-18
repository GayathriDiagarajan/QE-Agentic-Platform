# Skill: Requirement (User Story) Analysis

**When to load:** when analyzing, scoring, or improving a user story / requirement. Pair with `skill_global.md` (always) and the relevant domain skill (e.g. `skill_salesforce.md`).

**Purpose:** Assess an incoming user story for quality *before* test design. Check completeness, evaluate against INVEST, score it, and — if weak — rewrite it with human approval until it is strong enough.

> Edit this file to match your exact logic — the flow below is the starting point.

## Step 1 — Completeness check
Confirm the story contains:
- Title + clear description
- Actor / role ("As a … I want … so that …")
- Pre-conditions / assumptions
- **Acceptance criteria** (testable, ideally Given/When/Then)
- Data / fields involved
- Non-functional needs (perf, security, accessibility) if relevant
- Dependencies and out-of-scope notes
- any other impact screens, modules , functionalities
- negative flows to be covered

List any **missing items** explicitly.

## Step 2 — INVEST evaluation
Rate the story against each principle (and note issues):
- **I**ndependent — can it be built/tested without hidden coupling?
- **N**egotiable — describes the need, not a rigid solution?
- **V**aluable — clear user/business value?
- **E**stimable — enough detail to size it?
- **S**mall — fits in a sprint; not an epic in disguise?
- **T**estable — acceptance criteria are objectively verifiable?

## Step 3 — Score (out of 10)
Combine completeness + INVEST into an overall **score /10** with a one-line justification per deduction.
- give high weightage of acceptance criteria, roles, impacts, and in INVEST - give high weightage for testable, independant, valuable
- **Threshold = 8.** Score ≥ 8 → proceed to test design.
- Score < 8 → go to Step 4.

## Step 4 — Rewrite loop (with HIL)
1. Identify the specific gaps lowering the score.
2. Propose a **rewritten user story** (improved description + acceptance criteria) that addresses them.
3. **Human-in-the-loop:** present the rewrite + score to the user → they approve, edit, or reject.
4. Re-score the approved version. **Repeat until score ≥ 8.**

## Step 5 — Persist
On approval, **update the user story document** (Word/doc storage — no Jira) with the final, approved version and its score.

## Output (JSON the agent returns)
```
{
  "score": 0,
  "completenessGaps": ["..."],
  "invest": { "independent": "...", "negotiable": "...", "valuable": "...",
              "estimable": "...", "small": "...", "testable": "..." },
  "rewrittenStory": "…(if score < 8)…",
  "needsHumanApproval": true,
  "rationale": "why this score"
}
```

## Do
- Be specific about *why* a story scores low and *what* would fix it.
- Keep the rewrite faithful to the original intent — improve clarity, don't change scope silently.

## Don't
- Don't proceed to test design on a story scoring < 8 without an approved rewrite.
- Don't invent acceptance criteria the user can't confirm — surface them for approval.

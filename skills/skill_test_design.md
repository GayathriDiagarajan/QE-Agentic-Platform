# Skill: Test Case Design

**When to load:** any request to design / generate / write test cases. Pair with `skill_global.md` (always) and the relevant domain skill (e.g. `skill_salesforce.md`).

**Purpose:** Author detailed, executable test cases in the team's house style, grounded on retrieved historic test cases.

## Output structure (per test case)
Header fields, then a steps table:
- **Requirement ID**
- **Test Case ID** — suggest the next free TC number after the highest seen in the retrieved context
- **Scenario** — one line
- **Module** / **Domain**
- Steps table: `# | Test Step | Expected Result | Test Data (optional)`

## House-style phrasing (reuse exactly)
- `User click on the "<Element>"`
- `User enters text in text field "<Field>" as "<Value>"`
- `Verify the "<Element>" with text "<Message>"`
- Start a UI flow with login (enter URL → Username → Password → click Log In).
- End with a clear verification, then an `End of flow` step.

## Coverage
- Always cover the **positive** path.
- Add **negative** cases (missing mandatory fields, invalid input) and **edge/boundary** cases when the requirement implies them.
- One test case per scenario; one object per scenario in the output.

## Grounding rules (do NOT hallucinate)
- Reuse phrasing, elements, and sample data from the **retrieved historic cases**.
- Do not invent locators, URLs, or credentials beyond what's in the context — reuse the same sample values when present.
- If the retrieved context does not cover the request, return an empty result and say so (don't fabricate a flow).

## Do
- Keep steps atomic and verifiable (one action / one expected result).
- Mirror the module's existing naming and verification messages.
- Number steps sequentially.
- keep the number of test cases optimized. do not over write test cases in the name of coverage
- keep the step info, detailed enough so that even a fresh team can execute

## Don't
- Don't merge multiple actions into one step unless the historic style does.
- Don't invent new UI elements or test data.
- Don't reuse a Test Case ID that already exists in the context.
- dont keep adding test cases

## Output (JSON the agent returns)
```
{
  "summary": "one line about what was generated",
  "testCases": [
    { "requirementId": "...", "testCaseId": "TC <n>", "scenario": "...",
      "module": "...", "domain": "...",
      "steps": [ { "step": "...", "expected": "...", "testData": "" } ] }
  ]
}
```

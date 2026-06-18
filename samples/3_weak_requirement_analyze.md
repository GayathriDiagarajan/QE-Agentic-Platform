# Sample: 3_weak_requirement_analyze

**Request:** Analyze this user story
**Content:** As a user I want to create a lead.
**Router:** intent=`analyze`, domain=`salesforce` — salesforce domain inferred from lead creation user story

## Requirement analysis — 2/10
**Requirement quality: 2/10** ⚠️ needs improvement

The original story lacks detail, clarity, and specific acceptance criteria, making it hard to understand and test.

**Gaps:**
- missing description
- missing pre-conditions
- missing acceptance criteria
- missing fields involved
- missing non-functional needs

**INVEST:**
- **independent:** No hidden coupling is mentioned, but the story lacks detail
- **negotiable:** The story describes a need, but lacks flexibility in the solution
- **valuable:** Creating a lead has clear user/business value
- **estimable:** The story lacks enough detail to estimate the effort required
- **small:** The story seems small, but without more detail it's hard to tell
- **testable:** The story is not testable without more specific acceptance criteria

**Proposed rewrite (needs your approval):**

As a sales user, I want to create a new lead with mandatory fields (First Name, Last Name, Company) from the Leads tab, so that I can track potential customers. The lead should be created successfully with a confirmation message 'Lead "<name>" was created.' and be visible in the leads list. The story assumes the user has the necessary permissions to create leads.


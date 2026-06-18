# Sample: 2_insurance_design

**Request:** Write test cases
**Content:** Full quote for a new commercial property owner customer and view transaction history
**Router:** intent=`design`, domain=`other` — clear test case creation request

## Test cases (skills: global, test_design)
Generated test case for full quote for a new commercial property owner customer and view transaction history

### TC_1: Full quote for a new commercial property owner customer and view transaction history
**Requirement:** REQ-1 · **Module:** Commercial Property Owners · **Domain:** other

| # | Test Step | Expected Result | Test Data |
| - | - | - | - |
| 1 | User click on the "Login" button | User should be logged into the application |  |
| 2 | User select an agency | An agency should be selected |  |
| 3 | User select a product | Commercial Property Owners product should be selected |  |
| 4 | User initiate quote for new customer | Quote for a new customer should be initiated |  |
| 5 | User capture product details | Product details should be captured |  |
| 6 | User initiate full quote | Full quote for the customer should be initiated |  |
| 7 | User verify for quotation assumptions | Quotation assumptions should be displayed |  |
| 8 | User agree all the assumptions | Assumptions should be displayed |  |
| 9 | User initiate save & Continue | Save & continue should be initiated |  |
| 10 | User capture customer details | Customer details should be captured |  |
| 11 | User capture Business details | Business details should be captured |  |
| 12 | User capture customer requirements | Customer requirements should be captured |  |
| 13 | User initiate Save | Transaction history page should be displayed with business details |  |
| 14 | User view transaction history | Transaction history page should be displayed |  |
| 15 | End of flow |  |  |



## Reviewer — needs_revision (6/10)
**Review: needs_revision (6/10)** ⚠️

**Issues:**
- [medium] (grounding) The test case includes steps that seem to be invented (e.g., 'User agree all the assumptions') rather than being grounded in retrieved historic test cases or the provided requirement.
- [medium] (coverage) The test case covers the positive path but does not include negative or edge cases as suggested by the test-design skill.
- [low] (format) The test case steps are mostly atomic but could be improved for clarity and consistency in wording.
- [low] (clarity) Some steps lack specific expected results or test data, which could make the test case harder to execute.

**Suggestions:**
- Review the test case against historic cases for more accurate grounding.
- Consider adding negative and edge cases to improve coverage.
- Refine step wording for better clarity and consistency.
- Ensure each step has a clear expected result and includes relevant test data where applicable.

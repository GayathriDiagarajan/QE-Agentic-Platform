# Sample: 1_salesforce_design

**Request:** Write test cases
**Content:** Create a lead from the New button with all mandatory fields and save
**Router:** intent=`design`, domain=`salesforce` — Salesforce-specific feature to test

## Test cases (skills: global, test_design, salesforce)
Created a test case for creating a lead from the New button with all mandatory fields and save

### TC 7: Create a lead from the New button with all mandatory fields and save
**Requirement:** REQ-1 · **Module:** Lead Management · **Domain:** Salesforce

| # | Test Step | Expected Result | Test Data |
| - | - | - | - |
| 1 | Enter URL as https://sftest-dev-ed.develop.lightning.force.com/ | User should be able to enter URL |  |
| 2 | User enters text in text field "UserName" as "ajingabriel@gmail.com.dev" | User should be able to enter username text in the username text field |  |
| 3 | User enters text in text field "Password" as "salesforce321" | User should be able to enter password text in the password text field |  |
| 4 | User click on the "Log In button" | User should be able to click on the "Log In button" |  |
| 5 | Verify the "Home page" with text "Service Setup Home" | User should be in "Service Setup Home" homepage |  |
| 6 | User click on the "AppLauncher icon" | User should be able to click "App Launchericon" and display text field for search |  |
| 7 | User click on the "Search box text field" && User enters text in text field "Search box" as "Sales" | User should be able to enter "Sales" in the "Search text field" |  |
| 8 | User click on the "Sales" | User should be able to click on sales option |  |
| 9 | Verify the "Home page Title" with text "Sales" | User should be on "Sales" homepage |  |
| 10 | User click on the "Leads tab" | User should be able to click on the "Leads tab" |  |
| 11 | User click on the "New Button" | User should be able to click on the "New Button" |  |
| 12 | Verify the "New Lead Modal window" with text "New Lead" | User should be able to Verify the "New Lead Modal window" with text "New Lead" |  |
| 13 | User click on the "Salutation Dropdown" && User click on the "Mr." | User should be able to click on the "Salutation Dropdown" and User should be able to click on the "Mr." |  |
| 14 | User click on the "First Name Text field" && User enters text in text field "First Name" as "charlie" | User should be able to click on the "First Name Text field" and User should be able to enters text in text field "First Name" as "charlie" |  |
| 15 | User click on the "Last Name text field" && User enters text in text field "Last Name" as "chapli" | User should be able to click on the "Last Name text field" and User should be able to enters text in text field "Last Name" as "chapli" |  |
| 16 | User click on the "Company Text field" && User enters text in text field "Company" as "Atos" | User should be able to click on the "Company Text field" && User should be able to enters text in text field "Company" as "Atos" |  |
| 17 | User click on the "Save Button" | User should be able to click on the "Save Button" |  |
| 18 | Verify the "New Lead Pop up" with text "Lead "charlie chapli" was created." | User should be able to Verify the "New Lead Pop up" with text "Lead "charlie chapli" was created." |  |
| 19 | End of create a lead flow | END |  |



## Reviewer — needs_revision (6/10)
**Review: needs_revision (6/10)** ⚠️

**Issues:**
- [medium] (format) The test case steps are not in the required format. Each step should be in the format 'User [action] on the [element]' or 'Verify the [element] with text [message]'.
- [medium] (grounding) The test case uses specific credentials (username and password) which may not be valid or secure. It's better to use placeholders or generic values for credentials.
- [low] (clarity) Some steps are combined (e.g., step 13 and 14), which makes it harder to read and understand. It's better to break them down into separate steps.
- [low] (duplication) The test case includes steps for logging in and navigating to the Sales page, which may be common steps for other test cases. Consider breaking these out into separate test cases or using a more modular approach.

**Suggestions:**
- Revise the test case to follow the required format.
- Use placeholders or generic values for credentials.
- Break down combined steps into separate steps.
- Consider breaking out common steps into separate test cases or using a more modular approach.

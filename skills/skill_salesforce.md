# Skill: Salesforce Domain (CRM / Lead Management)

**When to load:** when the requirement or domain is Salesforce CRM (used by both requirement analysis and test design). Pair with `skill_global.md`.

**Purpose:** Domain conventions for Salesforce.

## Context
- App: Salesforce Lightning, **Sales** app. Navigation via **App Launcher** → search "Sales".
- Common objects: **Lead, Campaign, Task, Note, Event**, Opportunity, Contact.
- Login flow: enter URL → Username → Password → **Log In** → verify Home page.

## Common Lead-Management flows
- Create a lead: from the **Leads tab dropdown → New Lead**, from the **New button**, or from **Global Actions**.
- Save options: **Save**, **Save & New**.
- Edit lead / change fields (Industry, Status, Owner).
- Add a lead to a **Campaign** (from leads screen or related tab).
- Add **Note / Task / Event** related to a lead; delete a campaign/note.
- Typical verification: `Verify the "New Lead Pop up" with text "Lead "<name>" was created."`

## For REQUIREMENT ANALYSIS — a good Salesforce story specifies
- The **object** and **operation** (create/edit/delete Lead, etc.).
- **Fields** involved (mandatory vs optional), validation rules, picklist values (e.g. Industry).
- **Profile / permissions** and **page layout** assumptions.
- Entry point (which UI path), and expected **system messages**.

## For TEST DESIGN — Salesforce conventions
- Use the house-style phrasing and the real sample values from retrieved cases (username/password/URL, names like "charlie chapli", company "Atos").
- Cover the multiple entry points (New button vs Leads dropdown vs Global Actions) as separate scenarios when relevant.
- Negative cases: missing mandatory field (e.g. Company), cancel mid-flow.
- Always verify the success toast / record creation message.

## Don't
- Don't invent objects, fields, or messages not seen in the retrieved historic cases.

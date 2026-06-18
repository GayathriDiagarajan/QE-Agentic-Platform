"""
make_samples.py - generate sample outputs for the submission.

Runs a few scenarios through the live agents (Router -> Analyst/Designer/Reviewer
or Fallback) and saves each result to samples/<name>.md (+ .json), so the repo
ships with concrete sample outputs (as the rubric asks).

Run once (agents must be published in n8n):
  & "C:\\Users\\a823415\\qe-agent-venv\\Scripts\\python.exe" make_samples.py
"""

from __future__ import annotations

import json
import os
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv()
ROOT = Path(__file__).parent
SAMPLES = ROOT / "samples"
SAMPLES.mkdir(exist_ok=True)
BASE = os.getenv("N8N_BASE", "http://localhost:5678/webhook").rstrip("/")

SKILLS = {f.stem.replace("skill_", ""): f.read_text(encoding="utf-8")
          for f in (ROOT / "skills").glob("skill_*.md")}


def call(path, payload):
    r = requests.post(f"{BASE}/{path}", json=payload, timeout=180)
    r.raise_for_status()
    d = r.json()
    return (d[0] if d else {}) if isinstance(d, list) else d


SCENARIOS = [
    {"name": "1_salesforce_design", "request": "Write test cases",
     "content": "Create a lead from the New button with all mandatory fields and save"},
    {"name": "2_insurance_design", "request": "Write test cases",
     "content": "Full quote for a new commercial property owner customer and view transaction history"},
    {"name": "3_weak_requirement_analyze", "request": "Analyze this user story",
     "content": "As a user I want to create a lead."},
    {"name": "4_fallback_out_of_scope", "request": "Help me with this",
     "content": "What's the weather today?"},
]


def run(sc):
    route = call("qe-route", {"request": sc["request"], "content": sc["content"]})
    intent, domain = route.get("intent", "both"), route.get("domain", "other")
    result = {"scenario": sc["name"], "request": sc["request"], "content": sc["content"],
              "route": route, "intent": intent, "domain": domain}
    md = [f"# Sample: {sc['name']}", "",
          f"**Request:** {sc['request']}", f"**Content:** {sc['content']}",
          f"**Router:** intent=`{intent}`, domain=`{domain}` — {route.get('rationale','')}", ""]

    if intent == "unknown":
        fb = call("agent-fallback", {"request": sc["request"], "content": sc["content"]})
        result["fallback"] = fb
        md += ["## Fallback", fb.get("answer", "")]
    else:
        if intent in ("analyze", "both"):
            a = call("agent-reqanalysis", {"userStory": sc["content"], "domain": domain, "sessionId": sc["name"], "skills": SKILLS})
            result["analysis"] = a
            md += [f"## Requirement analysis — {a.get('score')}/10", a.get("answer", ""), ""]
        if intent in ("design", "both"):
            d = call("agent-testdesign", {"requirement": sc["content"], "requirementId": "REQ-1",
                                          "domain": domain, "sessionId": sc["name"], "skills": SKILLS})
            result["design"] = d
            md += [f"## Test cases (skills: {', '.join(d.get('skillsApplied', []))})", d.get("answer", ""), ""]
            if not d.get("refused"):
                rev = call("agent-review", {"requirement": sc["content"], "domain": domain,
                                            "testCases": d.get("testCases", []), "sessionId": sc["name"], "skills": SKILLS})
                result["review"] = rev
                md += [f"## Reviewer — {rev.get('verdict')} ({rev.get('score')}/10)", rev.get("answer", "")]

    (SAMPLES / f"{sc['name']}.md").write_text("\n".join(md), encoding="utf-8")
    (SAMPLES / f"{sc['name']}.json").write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"  saved samples/{sc['name']}.md")


def main():
    print(f"Generating samples via {BASE} ...")
    for sc in SCENARIOS:
        try:
            run(sc)
        except Exception as e:
            print(f"  FAILED {sc['name']}: {e}")
    print("Done.")


if __name__ == "__main__":
    main()

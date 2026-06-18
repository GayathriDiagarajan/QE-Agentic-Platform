"""
QE Agent — Streamlit orchestrator (Supervisor).

A multi-agent QE system: a Router agent classifies the request, then this
orchestrator coordinates specialized n8n agents — Requirement Analyst,
Test Designer, Reviewer — with a human-in-the-loop gate and a reviewer loop.

Agents (n8n webhooks):  /qe-route  /agent-reqanalysis  /agent-testdesign  /agent-review
Skills:                 loaded from skills/*.md and passed to each agent.
Grounding:              the Test Designer reuses the Week-2 hybrid /retrieve.

Run:  python -m streamlit run streamlit_app.py
"""

from __future__ import annotations

import io
import json
import os
import uuid
from datetime import datetime
from pathlib import Path

import requests
import streamlit as st
from docx import Document
from dotenv import load_dotenv
from openpyxl import Workbook

load_dotenv()

ROOT = Path(__file__).parent
SKILLS_DIR = ROOT / "skills"
OUT_DIR = ROOT / "output"
OUT_DIR.mkdir(exist_ok=True)
MEM_FILE = OUT_DIR / "qe_memory.json"
CKPT_FILE = OUT_DIR / "qe_checkpoint.json"

BASE = os.getenv("N8N_BASE", "http://localhost:5678/webhook").rstrip("/")
AUTH_NAME = os.getenv("N8N_AUTH_HEADER_NAME", "").strip()
AUTH_VAL = os.getenv("N8N_AUTH_HEADER_VALUE", "").strip()

st.set_page_config(page_title="QE Agentic Platform", page_icon="🧪", layout="wide")


# --------------------------------------------------------------------------- #
# Skills, memory, agent calls
# --------------------------------------------------------------------------- #
@st.cache_data(show_spinner=False)
def load_skills() -> dict:
    """skills/skill_<name>.md -> { '<name>': '<content>' }."""
    out = {}
    for f in SKILLS_DIR.glob("skill_*.md"):
        key = f.stem.replace("skill_", "")
        out[key] = f.read_text(encoding="utf-8")
    return out


def load_memory() -> dict:
    if MEM_FILE.exists():
        try:
            return json.loads(MEM_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"runs": 0, "last_domain": "", "preferences": {}}


def save_memory(mem: dict) -> None:
    MEM_FILE.write_text(json.dumps(mem, indent=2), encoding="utf-8")


# Checkpoint: persist the paused HIL run so it survives an app restart / refresh.
def save_checkpoint(p: dict) -> None:
    CKPT_FILE.write_text(json.dumps(p), encoding="utf-8")


def clear_checkpoint() -> None:
    try:
        CKPT_FILE.unlink()
    except FileNotFoundError:
        pass


def load_checkpoint():
    if CKPT_FILE.exists():
        try:
            return json.loads(CKPT_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return None


def call_agent(path: str, payload: dict, timeout: int = 180) -> dict:
    headers = {"Content-Type": "application/json"}
    if AUTH_NAME and AUTH_VAL:
        headers[AUTH_NAME] = AUTH_VAL
    r = requests.post(f"{BASE}/{path}", json=payload, headers=headers, timeout=timeout)
    r.raise_for_status()
    data = r.json()
    return (data[0] if data else {}) if isinstance(data, list) else data


SKILLS = load_skills()
if "session_id" not in st.session_state:
    st.session_state.session_id = str(uuid.uuid4())
if "pending" not in st.session_state:
    st.session_state.pending = load_checkpoint()   # resume a paused HIL run after restart
if "result" not in st.session_state:
    st.session_state.result = None
if "mem" not in st.session_state:
    st.session_state.mem = load_memory()


# --------------------------------------------------------------------------- #
# Exports
# --------------------------------------------------------------------------- #
REPO_COLS = ["Requirement ID", "test_case_id", "test_scenario", "Test Step", "Expected Result", "module", "Domain"]


def build_xlsx(test_cases: list[dict]) -> bytes:
    wb = Workbook(); ws = wb.active; ws.title = "TestCases"; ws.append(REPO_COLS)
    for tc in test_cases:
        for i, s in enumerate(tc.get("steps") or []):
            ws.append([
                tc.get("requirementId", "") if i == 0 else "",
                tc.get("testCaseId", "") if i == 0 else "",
                tc.get("scenario", "") if i == 0 else "",
                s.get("step", ""), s.get("expected", ""),
                tc.get("module", ""), tc.get("domain", ""),
            ])
    buf = io.BytesIO(); wb.save(buf); return buf.getvalue()


def build_docx(title: str, story: str, score) -> bytes:
    doc = Document(); doc.add_heading(title, 0)
    if score is not None:
        doc.add_paragraph(f"Requirement quality score: {score}/10")
    for para in str(story).split("\n"):
        doc.add_paragraph(para)
    buf = io.BytesIO(); doc.save(buf); return buf.getvalue()


def build_report_docx(res: dict) -> bytes:
    """One consolidated Test Design Report: analysis -> requirement -> test cases -> review -> trace."""
    doc = Document()
    doc.add_heading("Test Design Report", 0)
    doc.add_paragraph(f"Domain: {res.get('domain', '')}    |    Intent: {res.get('intent', '')}")

    a = res.get("analysis")
    if a:
        doc.add_heading("1. Requirement Analysis", level=1)
        doc.add_paragraph(f"Quality score: {a.get('score')}/10 ({'pass' if a.get('pass') else 'needs work'})")
        if a.get("completenessGaps"):
            doc.add_heading("Gaps", level=2)
            for g in a["completenessGaps"]:
                doc.add_paragraph(str(g), style="List Bullet")
        inv = a.get("invest") or {}
        if inv:
            doc.add_heading("INVEST", level=2)
            for k, v in inv.items():
                doc.add_paragraph(f"{k}: {v}", style="List Bullet")

    doc.add_heading("2. Requirement used for design", level=1)
    for line in str(res.get("story", "")).split("\n"):
        doc.add_paragraph(line)

    tcs = (res.get("design") or {}).get("testCases") or []
    if tcs:
        doc.add_heading("3. Test Cases", level=1)
        for tc in tcs:
            doc.add_heading(f"{tc.get('testCaseId', '')}: {tc.get('scenario', '')}", level=2)
            doc.add_paragraph(f"Requirement: {tc.get('requirementId', '')}  |  Module: {tc.get('module', '')}  |  Domain: {tc.get('domain', '')}")
            steps = tc.get("steps") or []
            if steps:
                t = doc.add_table(rows=1, cols=3)
                try:
                    t.style = "Light Grid Accent 1"
                except Exception:
                    pass
                h = t.rows[0].cells
                h[0].text, h[1].text, h[2].text = "#", "Test Step", "Expected Result"
                for i, s in enumerate(steps, 1):
                    r = t.add_row().cells
                    r[0].text, r[1].text, r[2].text = str(i), s.get("step", ""), s.get("expected", "")

    rev = res.get("review")
    if rev:
        doc.add_heading("4. Reviewer Verdict", level=1)
        doc.add_paragraph(f"Verdict: {rev.get('verdict')} ({rev.get('score')}/10)")
        for iss in rev.get("issues") or []:
            doc.add_paragraph(f"[{iss.get('severity', '')}] ({iss.get('area', '')}) {iss.get('detail', '')}", style="List Bullet")

    doc.add_heading("5. Agent trace", level=1)
    for step in res.get("trace", []):
        doc.add_paragraph(f"{step.get('agent', '')}: {step.get('detail', '')}", style="List Bullet")

    buf = io.BytesIO(); doc.save(buf); return buf.getvalue()


# --------------------------------------------------------------------------- #
# Orchestration
# --------------------------------------------------------------------------- #
def design_and_review(story: str, requirement_id: str, domain: str, trace: list) -> tuple:
    """Test Designer -> Reviewer; one revision pass if the reviewer asks for it."""
    sid = st.session_state.session_id
    d = call_agent("agent-testdesign", {"requirement": story, "requirementId": requirement_id,
                                        "domain": domain, "sessionId": sid, "skills": SKILLS})
    trace.append({"agent": "Test Designer", "skills": d.get("skillsApplied", []),
                  "detail": "refused" if d.get("refused") else f"{len(d.get('testCases', []))} test case(s)"})
    if d.get("refused"):
        return d, None, trace

    rev = call_agent("agent-review", {"requirement": story, "domain": domain, "testCases": d.get("testCases", []),
                                      "sessionId": sid, "skills": SKILLS})
    trace.append({"agent": "Reviewer", "detail": f"{rev.get('verdict')} ({rev.get('score')}/10), {len(rev.get('issues', []))} issue(s)"})

    issues = rev.get("issues", [])
    high_severity = any((i.get("severity") or "").lower() == "high" for i in issues)
    # Only spend a revision round when the reviewer flags a HIGH-severity issue.
    if rev.get("verdict") != "approved" and high_severity:
        feedback = "; ".join(i.get("detail", "") for i in issues)
        story2 = story + "\n\nReviewer feedback to address:\n" + feedback
        d = call_agent("agent-testdesign", {"requirement": story2, "requirementId": requirement_id,
                                            "domain": domain, "sessionId": sid, "skills": SKILLS})
        trace.append({"agent": "Test Designer (revision)", "detail": f"{len(d.get('testCases', []))} test case(s)"})
        rev = call_agent("agent-review", {"requirement": story, "domain": domain, "testCases": d.get("testCases", []),
                                          "sessionId": sid, "skills": SKILLS})
        trace.append({"agent": "Reviewer (2nd pass)", "detail": f"{rev.get('verdict')} ({rev.get('score')}/10)"})
    return d, rev, trace


def finish(intent, domain, story, requirement_id, analysis, trace):
    """Run the design half (if intent needs it) and store the final result."""
    design, review = None, None
    if intent in ("design", "both"):
        design, review, trace = design_and_review(story, requirement_id, domain, trace)
    st.session_state.result = {"intent": intent, "domain": domain, "story": story,
                               "analysis": analysis, "design": design, "review": review, "trace": trace}
    mem = st.session_state.mem
    mem["runs"] = mem.get("runs", 0) + 1
    mem["last_domain"] = domain
    save_memory(mem)
    st.session_state.pending = None
    clear_checkpoint()


def start_run(request: str, content: str, domain_override: str):
    sid = st.session_state.session_id
    trace = []
    route = call_agent("qe-route", {"request": request, "content": content,
                                    "domain": "" if domain_override == "auto" else domain_override})
    intent, domain = route.get("intent", "both"), route.get("domain", "other")
    trace.append({"agent": "Router", "detail": f"intent={intent}, domain={domain} — {route.get('rationale', '')}"})

    # FALLBACK agent: request is out of QE scope
    if intent == "unknown":
        fb = call_agent("agent-fallback", {"request": request, "content": content})
        trace.append({"agent": "Fallback", "detail": "request out of QE scope"})
        st.session_state.result = {"intent": "unknown", "domain": domain, "story": content,
                                   "analysis": None, "design": None, "review": None,
                                   "fallback": fb.get("answer", ""), "trace": trace}
        st.session_state.pending = None
        clear_checkpoint()
        return

    analysis = None
    if intent in ("analyze", "both"):
        analysis = call_agent("agent-reqanalysis", {"userStory": content, "domain": domain,
                                                    "sessionId": sid, "skills": SKILLS})
        trace.append({"agent": "Requirement Analyst", "skills": analysis.get("skillsApplied", []),
                      "detail": f"score {analysis.get('score')}/10 ({'pass' if analysis.get('pass') else 'needs work'})"})
        if not analysis.get("pass"):
            # HUMAN-IN-THE-LOOP: stop and ask for approval of the rewrite
            st.session_state.pending = {
                "intent": intent, "domain": domain, "originalStory": content,
                "draft": analysis.get("rewrittenStory") or content,
                "analysis": analysis, "trace": trace, "request": request,
            }
            save_checkpoint(st.session_state.pending)   # durable: survives restart
            st.session_state.result = None
            return
        # passes as-is
        finish(intent, domain, content, "REQ-1", analysis, trace)
        return

    # design-only
    finish(intent, domain, content, "REQ-1", None, trace)


# --------------------------------------------------------------------------- #
# Sidebar
# --------------------------------------------------------------------------- #
with st.sidebar:
    st.header("🧪 QE Agentic Platform")
    st.caption("Router + Requirement Analyst + Test Designer + Reviewer + Fallback (n8n), orchestrated with HIL & MCP.")
    st.divider()
    st.markdown("**Agents (n8n):** Router · Analyst · Designer · Reviewer")
    st.markdown("**Skills loaded:** " + ", ".join(sorted(SKILLS.keys())))
    mem = st.session_state.mem
    st.caption(f"🧠 Persistent memory: {mem.get('runs', 0)} past run(s), last domain: {mem.get('last_domain') or '—'}")
    st.divider()
    if st.button("🔄 New session", use_container_width=True):
        st.session_state.session_id = str(uuid.uuid4())
        st.session_state.pending = None
        st.session_state.result = None
        st.rerun()


# --------------------------------------------------------------------------- #
# Main
# --------------------------------------------------------------------------- #
st.markdown(
    """
    <style>
      .qe-hero {
        background: linear-gradient(120deg, #6C5CE7 0%, #8E7CFF 55%, #00B894 100%);
        padding: 1.5rem 1.9rem; border-radius: 16px; margin: 0 0 1.1rem 0;
        box-shadow: 0 8px 24px rgba(108,92,231,0.28);
      }
      .qe-hero h1 { color: #ffffff; margin: 0; font-size: 2rem; font-weight: 800; letter-spacing: .2px; }
      .qe-hero p  { color: rgba(255,255,255,.92); margin: .35rem 0 0 0; font-size: .98rem; }
      .qe-pills { margin-top: .7rem; }
      .qe-pill {
        display: inline-block; background: rgba(255,255,255,.18); color: #fff;
        padding: 3px 11px; border-radius: 999px; font-size: .74rem; font-weight: 600;
        margin: 0 6px 6px 0; border: 1px solid rgba(255,255,255,.25);
      }
    </style>
    <div class="qe-hero">
      <h1>🧪 QE Agentic Platform</h1>
      <p>Multi-agent quality engineering — a router orchestrates <b>analyze · design · review</b>, grounded on your historic test cases, with human-in-the-loop.</p>
      <div class="qe-pills">
        <span class="qe-pill">🧭 Router</span>
        <span class="qe-pill">📋 Requirement Analyst</span>
        <span class="qe-pill">🧪 Test Designer</span>
        <span class="qe-pill">🧐 Reviewer</span>
        <span class="qe-pill">🚧 Fallback</span>
        <span class="qe-pill">🔌 MCP</span>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

MODE_TO_REQUEST = {
    "Analyze + Design": "analyze the requirement and then design test cases",
    "Analyze only": "analyze the requirement only",
    "Design only": "write test cases only",
}

with st.form("run"):
    content = st.text_area("Requirement / User story", height=140,
                           placeholder="As a sales rep, I want to create a Lead from the New button…")
    c1, c2 = st.columns([3, 1])
    mode = c1.radio("What should the agent do?", list(MODE_TO_REQUEST.keys()), horizontal=True, index=0)
    domain_override = c2.selectbox("Domain", ["auto", "salesforce", "manufacturing", "other"], index=0)
    go = st.form_submit_button("▶ Run", type="primary", use_container_width=True)

SPIN = {
    "Analyze + Design": "Routing → analyzing → designing → reviewing…",
    "Analyze only": "Routing → analyzing the requirement…",
    "Design only": "Routing → designing test cases → reviewing…",
}

if go and content.strip():
    with st.spinner(SPIN.get(mode, "Running agents…")):
        try:
            start_run(MODE_TO_REQUEST[mode], content, domain_override)
        except requests.exceptions.RequestException as e:
            st.error(f"Could not reach an agent at `{BASE}`. Are the n8n workflows published?\n\n`{e}`")

# ---- Human-in-the-loop gate -------------------------------------------------
if st.session_state.pending:
    p = st.session_state.pending
    a = p["analysis"]
    st.warning(f"⚠️ Requirement scored **{a.get('score')}/10** — needs your approval before test design (human-in-the-loop).")
    with st.expander("Analyst findings", expanded=True):
        st.markdown(a.get("answer", ""))
    edited = st.text_area("Approve or edit the improved user story:", value=p["draft"], height=180, key="hil_edit")
    h1, h2 = st.columns(2)
    if h1.button("✅ Approve & continue", type="primary", use_container_width=True):
        p["trace"].append({"agent": "Human", "detail": "approved the revised requirement"})
        try:
            with st.spinner("Approved → Test Designer → Reviewer… (2–4 model calls, ~30–60s)"):
                finish(p["intent"], p["domain"], edited, "REQ-1", a, p["trace"])
            st.rerun()
        except requests.exceptions.RequestException as e:
            st.error(f"Agent call failed (Nebius may be throttling — wait and retry): {e}")
    if h2.button("🔁 Re-analyze edited", use_container_width=True):
        try:
            with st.spinner("Re-scoring the edited story…"):
                a2 = call_agent("agent-reqanalysis", {"userStory": edited, "domain": p["domain"],
                                                      "sessionId": st.session_state.session_id, "skills": SKILLS})
            p["analysis"], p["draft"] = a2, (a2.get("rewrittenStory") or edited)
            p["trace"].append({"agent": "Requirement Analyst (re-score)", "detail": f"score {a2.get('score')}/10"})
            st.rerun()
        except requests.exceptions.RequestException as e:
            st.error(f"Re-analyze failed: {e}")

# ---- Results ----------------------------------------------------------------
res = st.session_state.result
if res:
    st.subheader("🧭 Agent trace")
    for step in res["trace"]:
        skills = (" · skills: " + ", ".join(step["skills"])) if step.get("skills") else ""
        st.markdown(f"- **{step['agent']}** — {step.get('detail', '')}{skills}")

    if res.get("fallback"):
        st.info("🚧 " + res["fallback"])

    if res.get("analysis"):
        with st.expander(f"📋 Requirement analysis — {res['analysis'].get('score')}/10", expanded=False):
            st.markdown(res["analysis"].get("answer", ""))
            st.download_button("⬇️ Approved user story (.docx)",
                               data=build_docx("User Story", res["story"], res["analysis"].get("score")),
                               file_name="user_story.docx", use_container_width=True)

    d, rev = res.get("design"), res.get("review")
    if d:
        if d.get("refused"):
            st.error(d.get("answer", "Refused."))
        else:
            st.subheader("🧪 Test cases")
            st.markdown(d.get("answer", ""))
            st.download_button("⬇️ Test cases (.xlsx)", data=build_xlsx(d.get("testCases", [])),
                               file_name="test_cases.xlsx", use_container_width=True)
        if rev:
            badge = "🟢" if rev.get("verdict") == "approved" else "🟠"
            with st.expander(f"{badge} Reviewer verdict — {rev.get('verdict')} ({rev.get('score')}/10)", expanded=True):
                st.markdown(rev.get("answer", ""))

    # Consolidated Test Design Report (analysis + test cases + review in one .docx)
    if res.get("analysis") or ((res.get("design") or {}).get("testCases")):
        st.divider()
        st.download_button("⬇️ Full Test Design Report (.docx)", data=build_report_docx(res),
                           file_name="test_design_report.docx", type="primary", use_container_width=True)

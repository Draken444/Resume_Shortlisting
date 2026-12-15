"""Resume Shortlister: Streamlit interface and workflow orchestration."""
from html import escape

import streamlit as st

from ai_engine.ai_router import evaluate_batch
from resume_processor.docx_extractor import extract_docx
from resume_processor.file_loader import load_resume_files
from resume_processor.image_ocr import extract_image
from resume_processor.pdf_extractor import extract_pdf
from resume_processor.text_cleaner import clean_text

st.set_page_config(page_title="Shortlist Studio", page_icon="✦", layout="wide", initial_sidebar_state="collapsed")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');
:root { --ink:#172327; --muted:#738184; --line:#e2ebe7; --teal:#087e70; }
.stApp {
  color:var(--ink); font-family:'DM Sans',sans-serif;
  background:radial-gradient(ellipse at 8% 12%,rgba(189,236,216,.45),transparent 30%),radial-gradient(ellipse at 92% 72%,rgba(194,224,239,.42),transparent 31%),#f6faf8;
  background-size:150% 150%; animation:ambient-shift 22s ease-in-out infinite alternate;
}
@keyframes ambient-shift { from {background-position:0% 0%;} to {background-position:100% 100%;} }
@keyframes orbit { to {transform:rotate(360deg);} }
@media (prefers-reduced-motion: reduce) { *,*::before,*::after {animation-duration:.01ms!important;animation-iteration-count:1!important;scroll-behavior:auto!important;} }
[data-testid="stHeader"] { background:transparent; }
.block-container { max-width:1480px !important; width:calc(100% - 48px); padding:1.6rem 2rem 4rem !important; }
h1,h2,h3 { font-family:'Manrope',sans-serif !important; color:var(--ink); letter-spacing:-.035em; }
.brand { font-size:.82rem; font-weight:700; color:var(--teal); letter-spacing:.12em; text-transform:uppercase; }
.hero { position:relative; overflow:hidden; background:linear-gradient(120deg,#102c2a,#14574d 68%,#247c69); color:#f4fffa; border-radius:24px; padding:38px 42px; margin:14px 0 30px; box-shadow:0 16px 40px #163d3520; }
.hero:after { content:''; position:absolute; right:-62px; top:-176px; width:410px; height:410px; border:1px solid #a1e8d077; border-radius:50%; box-shadow:0 0 0 34px #a1e8d01a,0 0 0 72px #a1e8d012,0 0 0 112px #a1e8d00b; animation:orbit 48s linear infinite; }
.hero h1 { position:relative; z-index:1; color:#fff !important; font-size:clamp(2.2rem,4vw,3.2rem); margin:.4rem 0 .55rem; }
.hero p { position:relative; z-index:1; color:#d0e8df; margin:0; max-width:720px; font-size:1.06rem; }
.hero-kicker { position:relative; z-index:1; color:#9de2ca; text-transform:uppercase; letter-spacing:.16em; font-size:.72rem; font-weight:700; }
.small-note { color:var(--muted); font-size:.9rem; }
div[data-testid="stVerticalBlockBorderWrapper"] { background:rgba(255,255,255,.90); border:1px solid var(--line); border-radius:20px; padding:12px 18px; box-shadow:0 10px 30px #1a3b300b; }
section[data-testid="stFileUploader"] { background:#f8fbf9; border:1px dashed #a8c8be; border-radius:14px; padding:8px; }
.stButton>button { background:#087e70 !important; color:white !important; border:0 !important; border-radius:10px !important; font-weight:700 !important; padding:.72rem 1.15rem !important; }
.stButton>button:hover { background:#06685c !important; }
div[data-testid="stExpander"] { background:#fff; border:1px solid #dce9e4; border-radius:18px; margin:14px 0; overflow:hidden; box-shadow:0 8px 24px #1a3b3011; }
div[data-testid="stExpander"] details summary { padding:19px 24px; min-height:92px; font-family:'DM Sans',sans-serif; font-weight:500; }
div[data-testid="stExpander"] details summary:hover { background:#fbfdfc; }
div[data-testid="stExpander"] details summary div[data-testid="stMarkdownContainer"] p { margin:2px 0; line-height:1.55; }
div[data-testid="stExpander"] details summary div[data-testid="stMarkdownContainer"] p:first-child { color:#172327; font:700 1.08rem 'Manrope',sans-serif; overflow-wrap:anywhere; }
div[data-testid="stExpander"] details summary div[data-testid="stMarkdownContainer"] p:nth-child(2) { color:#738184; font-size:.9rem; }
div[data-testid="stExpander"] details summary div[data-testid="stMarkdownContainer"] p:nth-child(2) strong { color:#087e70; font:800 1.22rem 'Manrope',sans-serif; }
div[data-testid="stExpander"] details summary code { color:#087e70; background:#e4f5ef; border:0; border-radius:999px; padding:4px 10px; font:700 .8rem 'DM Sans',sans-serif; }
div[data-testid="stExpander"] details[open] summary { border-bottom:1px solid var(--line); }
@media (max-width:800px) { .block-container {width:100%;padding:1rem 1rem 3rem!important;} .hero {padding:28px 24px;} .hero:after {right:-220px;} }
</style>
<div class="brand">✦ Shortlist Studio</div>
<div class="hero"><div class="hero-kicker">Recruiting workspace</div><h1>Find the right fit.</h1><p>Review resumes against the role, compare evidence, and build a focused shortlist with AI assisted decision support.</p></div>
""", unsafe_allow_html=True)

st.markdown("### Set up your review")
st.markdown('<p class="small-note">Add role details and resumes to prepare a structured, job-related review.</p>', unsafe_allow_html=True)

source = st.radio(
    "Choose how to add resumes",
    ["Upload files", "Select a folder"],
    horizontal=True,
    key="resume_source",
)
left, right = st.columns([1.08, .92], gap="large")
with left, st.container(border=True):
    st.markdown("#### Role details")
    role = st.text_input("Job role *", placeholder="e.g. Clinical Data Analyst Intern", key="job_role")
    description = st.text_area("Job description or required skills", placeholder="Add responsibilities, essential skills, and experience relevant to this role…", height=130, key="job_description")
    salary = st.text_input("Offered salary", placeholder="e.g. ₹25,000 per month (optional)", key="offered_salary")
    shortlist_size = st.number_input("Desired shortlist size", min_value=1, value=5, step=1, key="shortlist_size")

with right, st.container(border=True):
    st.markdown("#### Add resumes")
    uploads = []
    if source == "Upload files":
        selected_files = st.file_uploader(
            "Drop resume files here or browse",
            type=["pdf", "docx", "jpg", "jpeg", "png"],
            accept_multiple_files=True,
            key="resume_file_upload",
            help="Select one or more PDF, DOCX, JPG, JPEG, or PNG files.",
        )
        uploads = selected_files or []
    else:
        selected_files = st.file_uploader(
            "Choose a folder of resumes",
            type=["pdf", "docx", "jpg", "jpeg", "png"],
            accept_multiple_files="directory",
            key="resume_folder_upload",
            help="Choose a folder; your browser will let you browse to it. Supported files in the selected folder are added.",
        )
        uploads = selected_files or []
        st.markdown('<p class="small-note">Click <b>Browse folder</b> to open your computer’s folder picker. The folder contents are sent to this local app for processing.</p>', unsafe_allow_html=True)
    st.markdown('<p class="small-note">Supported: PDF, DOCX, JPG, JPEG, PNG</p>', unsafe_allow_html=True)

submitted = st.button("✦  Evaluate candidates", type="primary", width="stretch")

if submitted:
    st.session_state.pop("shortlist_results", None)
    st.session_state.pop("shortlist_candidates", None)
    if not role.strip():
        st.error("Enter a job role before starting the review.")
    elif not uploads:
        st.error("Add at least one resume or select a folder before starting the review.")
    else:
        candidates = load_resume_files(uploads)
        for candidate in candidates:
            if candidate["extraction_status"] == "error":
                candidate.pop("file_bytes", None)
                continue
            try:
                data, suffix = candidate.pop("file_bytes"), candidate["file_type"]
                if suffix == ".pdf":
                    text = extract_pdf(data)
                elif suffix == ".docx":
                    text = extract_docx(data)
                else:
                    text = extract_image(data)
                candidate["extracted_text"] = clean_text(text)
                if not candidate["extracted_text"]:
                    raise ValueError("No text could be extracted from this file.")
                candidate["extraction_status"] = "ok"
            except Exception as exc:
                candidate["extraction_status"] = "error"
                candidate["extraction_error"] = str(exc)
                candidate.pop("file_bytes", None)
        usable = [c for c in candidates if c["extraction_status"] == "ok"]
        failed = [c for c in candidates if c["extraction_status"] != "ok"]
        st.session_state["shortlist_candidates"] = candidates
        if failed:
            st.warning(f"{len(failed)} file(s) need attention. Successfully extracted resumes can still be reviewed.")
            for item in failed:
                st.caption(f"{item['file_name']}: {item['extraction_error']}")
        if usable:
            try:
                with st.spinner("Reading resumes and evaluating role fit…"):
                    results = evaluate_batch(candidates, role.strip(), description.strip(), salary.strip(), int(shortlist_size))
                st.session_state["shortlist_results"] = results
                st.session_state["shortlist_job"] = role.strip()
            except NotImplementedError as exc:
                st.error(str(exc))
            except Exception as exc:
                st.error(f"Review could not be completed: {exc}")
        else:
            st.error("No resumes could be extracted. Check the file formats and OCR setup, then try again.")

def render_points(value):
    """Render AI-generated strengths/weaknesses as readable bullets, not JSON widgets."""
    if isinstance(value, (list, tuple)):
        if not value:
            st.caption("No specific points provided.")
            return
        for point in value:
            st.markdown(f"- {escape(str(point))}", unsafe_allow_html=True)
    elif isinstance(value, dict):
        for label, point in value.items():
            st.markdown(f"- **{escape(str(label))}:** {escape(str(point))}", unsafe_allow_html=True)
    elif value is None:
        st.caption("Not provided.")
    else:
        st.text(str(value))


results = st.session_state.get("shortlist_results")
candidates = st.session_state.get("shortlist_candidates", [])
if results and candidates:
    st.markdown("---")
    st.markdown("### Candidate shortlist")
    st.markdown(f'<p class="small-note">Role: {escape(st.session_state.get("shortlist_job", ""))} | {len(results)} candidate evaluations | Review these results as decision support.</p>', unsafe_allow_html=True)
    by_id = {candidate["candidate_id"]: candidate for candidate in candidates}
    for item in results:
        candidate = by_id.get(item["candidate_id"], {})
        filename = escape(candidate.get("file_name", "Candidate"))
        rank, score = item["rank"], item["compatibility_score"]
        with st.expander(f"**{filename}**  \n\n`Rank #{rank}`  |  **{score}/100** compatibility", expanded=False):
            st.markdown("**Selection explanation**")
            st.write(item["selection_explanation"])
            first, second, third = st.columns(3)
            with first:
                st.markdown("**Strengths**")
                render_points(item["strengths"])
            with second:
                st.markdown("**Areas to review**")
                render_points(item["weaknesses"])
            with third:
                st.markdown("**Recommendation**")
                st.write(item["recommendation"])
                st.markdown("**Salary compatibility**")
                st.write(item["salary_compatibility"])

st.markdown('<p class="small-note" style="text-align:center;margin-top:42px">AI results support recruiter review. Hiring decisions remain with a human.</p>', unsafe_allow_html=True)

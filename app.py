"""Interactive SkillMatch demo. Run: python -m streamlit run app.py"""
import streamlit as st
from skillmatch.data import default_path, load_jobs, SAMPLE
from skillmatch.search import SearchEngine
from skillmatch.text import expand_query

st.set_page_config(page_title="SkillMatch", page_icon="🔎")
st.title("SkillMatch")
st.write("Find job postings using your skills and interests.")


@st.cache_resource
def get_engine(path, modified_time):
    return SearchEngine(load_jobs(path))


path = default_path()
try:
    engine = get_engine(str(path), path.stat().st_mtime_ns)
except (OSError, ValueError) as error:
    st.error(f"Could not load dataset: {error}")
    st.stop()

if path == SAMPLE:
    st.warning("Demo dataset: fictional job postings for testing only.")
else:
    st.caption("Historical dataset snapshot; postings may no longer be open.")
st.caption(f"Indexed postings: {len(engine.jobs):,}")
with st.form("search_form"):
    query = st.text_input("Describe your ideal job", placeholder="Entry level Python machine learning engineer")
    mode = st.radio("Retrieval method", ["baseline", "enhanced"], horizontal=True,
                    format_func=lambda value: "BM25" if value == "baseline" else "Enhanced BM25")
    top_k = st.selectbox("Number of results", [5, 10, 20], index=1)
    submitted = st.form_submit_button("Search")

if submitted:
    if not query.strip():
        st.info("Enter a search query.")
    else:
        results = engine.search(query, mode, top_k)
        if mode == "enhanced":
            st.caption("Added search terms: " + (", ".join(expand_query(query)) or "None"))
        st.write(f"{len(results)} matching postings")
        for rank, result in enumerate(results, 1):
            job = result["job"]
            with st.container(border=True):
                st.subheader(f"{rank}. {job['title']}")
                st.caption(" | ".join(value for value in (job["company"], job["location"]) if value))
                st.write(f"Ranking score: {result['score']:.3f}")
                st.write("Matched skills: " + (", ".join(result["matched_skills"]) or "None detected"))
                st.write(job["description"][:400] + ("…" if len(job["description"]) > 400 else ""))
                with st.expander("Full description and qualifications"):
                    st.write(job["description"])
                    if job["qualifications"]:
                        st.write(job["qualifications"])
                    if job["skills"]:
                        st.write("Listed skills: " + job["skills"])
                if job["url"].startswith(("https://", "http://")):
                    st.link_button("Original posting", job["url"])
        if not results:
            st.info("Try different skills or broader search terms.")

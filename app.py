import tempfile
import os
from pathlib import Path
import streamlit as st
from forgeai.factory import run_factory
from forgeai.config import runtime_diagnostic
st.set_page_config(page_title='ForgeAI'); st.title('ForgeAI — The Agent That Builds Agents'); brief=st.text_area('Agent brief'); files=st.file_uploader('Supporting documents',accept_multiple_files=True)
status=runtime_diagnostic(); provider=status['selected_provider']
if provider=='gemini' and not status['gemini_key_loaded']: st.warning('Gemini is selected but GEMINI_API_KEY is missing; ForgeAI will use deterministic fallback paths.')
st.caption(f"Requested provider: {provider} | Gemini key configured: {'Yes' if status['gemini_key_loaded'] else 'No'} | Semantic retrieval available: {'Yes' if status['sentence_transformers_available'] and status['faiss_available'] else 'No'}")
if st.button('Build agent') and brief:
    with tempfile.TemporaryDirectory() as tmp:
        docs=Path(tmp)/'docs'; docs.mkdir()
        for f in files or []:
            # Browser-provided names are untrusted; keep every upload contained
            # in the request directory and avoid duplicate-name overwrites.
            name=Path(f.name).name
            if not name:
                continue
            target=docs/name
            if target.exists():
                target=docs/f"{target.stem}_{len(list(docs.iterdir()))}{target.suffix}"
            target.write_bytes(f.getvalue())
        out=Path(tmp)/'run'; result=run_factory(brief,str(docs),str(out))
        st.session_state['forgeai_result']=result
        st.session_state['forgeai_artifacts']={name:(out/name).read_bytes() for name in ['requirements.json','groundability.json','agent_definition.json','quality_report.md']}

# Download buttons trigger a normal Streamlit rerun. Persisting bytes in the
# session keeps all artifacts available after each individual download.
if 'forgeai_result' in st.session_state:
    result=st.session_state['forgeai_result']; execution=result['execution']
    st.success(f"Built {result['cases']} evaluations; final score {result['score']:.0%}")
    st.info(f"Actual mode: {execution['mode']} | Provider: {execution['provider']} | Model: {execution['generation_model']} | Retrieval: {execution['retrieval_method']} | Embedding: {execution['embedding_model']} | Judge: {execution['judge_method']}")
    if execution.get('fallback_reason'): st.warning(f"Fallback reason: {execution['fallback_reason']}")
    st.subheader('Download artifacts')
    for name,content in st.session_state['forgeai_artifacts'].items():
        st.download_button(name,content,file_name=name,key=f'download_{name}')

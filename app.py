import tempfile
import os
from pathlib import Path
import streamlit as st
from forgeai.factory import run_factory
st.set_page_config(page_title='ForgeAI'); st.title('ForgeAI — The Agent That Builds Agents'); brief=st.text_area('Agent brief'); files=st.file_uploader('Supporting documents',accept_multiple_files=True)
provider=os.getenv('FORGEAI_LLM_PROVIDER','fallback').lower()
if provider=='gemini' and not os.getenv('GEMINI_API_KEY'): st.warning('Gemini is selected but GEMINI_API_KEY is missing; ForgeAI will use deterministic fallback paths.')
st.caption(f"Configured provider: {provider} | Retrieval: {os.getenv('FORGEAI_RETRIEVAL_MODE','lexical')}")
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
        out=Path(tmp)/'run'; result=run_factory(brief,str(docs),str(out)); st.success(f"Built {result['cases']} evaluations; final score {result['score']:.0%}")
        st.info(f"Mode: {result['execution']['mode']} | Provider: {provider} | Model: {result['execution']['generation_model']} | Embedding: {result['execution']['embedding_model']} | Judge: {result['execution']['judge_method']}")
        for name in ['requirements.json','groundability.json','agent_definition.json','quality_report.md']:
            st.download_button(name,(out/name).read_bytes(),file_name=name)

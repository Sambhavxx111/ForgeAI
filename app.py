import tempfile
from pathlib import Path
import streamlit as st
from forgeai.factory import run_factory
st.set_page_config(page_title='ForgeAI'); st.title('ForgeAI — The Agent That Builds Agents'); brief=st.text_area('Agent brief'); files=st.file_uploader('Supporting documents',accept_multiple_files=True)
if st.button('Build agent') and brief:
    with tempfile.TemporaryDirectory() as tmp:
        docs=Path(tmp)/'docs'; docs.mkdir()
        for f in files or []: (docs/f.name).write_bytes(f.getvalue())
        out=Path(tmp)/'run'; result=run_factory(brief,str(docs),str(out)); st.success(f"Built {result['cases']} evaluations; final deterministic score {result['score']:.0%}")
        for name in ['requirements.json','groundability.json','agent_definition.json','quality_report.md']:
            st.download_button(name,(out/name).read_bytes(),file_name=name)

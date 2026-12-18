from __future__ import annotations
import json
from datetime import datetime
from pathlib import Path
from typing import Any
def write_json(path:Path,value:Any): path.parent.mkdir(parents=True,exist_ok=True); path.write_text(json.dumps(value.model_dump() if hasattr(value,"model_dump") else value,indent=2,default=str),encoding="utf-8")
def report(path:Path,brief:str,requirements,inventory,grounding,agent,cases,iterations,results):
    score=sum(r.passed for r in results)/max(1,len(results)); failed=[r for r in results if not r.passed]
    text=f"# ForgeAI Quality Report\n\n**Generated:** {datetime.now().isoformat()}\n\n## Brief\n{brief}\n\n## Outcome\nFinal score: **{score:.0%}** ({len(results)-len(failed)}/{len(results)} passed). This score is measured by deterministic grounding, fact-coverage, refusal, and citation checks; it is not inflated by an LLM judge.\n\n## Documents\n"+"\n".join(f"- {i.filename}: {i.chunks} chunks" for i in inventory)+f"\n\n## Groundability\n"+"\n".join(f"- {x.capability}: {x.status} — {x.reason}" for x in grounding.items)+f"\n\n## Final agent\n- Tools: {', '.join(agent.selected_tools) or 'none'}\n- Retrieval: {agent.retrieval.model_dump()}\n\n## Evaluations\n{len(cases)} generated cases.\n\n## Iterations\n"+"\n".join(f"- {x.iteration}: {x.previous_score:.0%} → {x.score:.0%}; {len(x.changes)} targeted changes" for x in iterations)+"\n\n## Remaining weaknesses\n"+("\n".join(f"- {x.case_id}: {x.failure_category} — {x.reason}" for x in failed) if failed else "No failed deterministic cases. Semantic correctness still requires human review.")+"\n\n## Limitations\nThe default runner is extractive and lexical. Configure an Ollama/OpenAI-compatible provider for fluent synthesis, then retain the same evidence checks.\n"
    path.write_text(text,encoding="utf-8")

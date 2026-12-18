from __future__ import annotations
from pathlib import Path
from forgeai.ingestion import ingest
from forgeai.intake import analyze_brief
from forgeai.grounding import check_groundability
from forgeai.generation import generate_agent
from forgeai.evaluation import generate_cases
from forgeai.runtime import AgentRunner
from forgeai.judging import judge
from forgeai.optimization import optimize
from forgeai.reporting import write_json,report
def run_factory(brief:str,docs:str,output:str,interactive:bool=False):
    out=Path(output); out.mkdir(parents=True,exist_ok=True); (out/'input').mkdir(exist_ok=True); (out/'input'/'brief.txt').write_text(brief,encoding='utf-8')
    chunks,inventory=ingest(docs); requirements,questions=analyze_brief(brief,inventory,interactive); grounding=check_groundability(requirements,chunks,[]); agent=generate_agent(requirements,grounding); cases=generate_cases(chunks,requirements,agent)
    write_json(out/'requirements.json',requirements); write_json(out/'clarification_questions.json',questions); write_json(out/'document_inventory.json',[x.model_dump() for x in inventory]); write_json(out/'groundability.json',grounding); write_json(out/'agent_definition.json',agent); write_json(out/'evals.json',[x.model_dump() for x in cases])
    iterations=[]; results=[]; prior=0.0
    for i in range(4):
        runner=AgentRunner(agent,chunks); results=[judge(c,runner.ask(c.question)) for c in cases]; log=optimize(agent,results,i,prior); iterations.append(log); write_json(out/'iterations'/f'iteration_{i}.json',{"log":log.model_dump(),"results":[r.model_dump() for r in results]}); prior=log.score
        if log.stop_reason or i>=3: break
    write_json(out/'final_scorecard.json',{"score":prior,"results":[r.model_dump() for r in results]}); report(out/'quality_report.md',brief,requirements,inventory,grounding,agent,cases,iterations,results)
    return {"output":str(out),"score":prior,"cases":len(cases),"questions":questions}

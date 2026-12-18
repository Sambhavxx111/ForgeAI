from __future__ import annotations
from pathlib import Path
import os
from forgeai.ingestion import ingest
from forgeai.intake import analyze_brief
from forgeai.grounding import check_groundability
from forgeai.generation import generate_agent
from forgeai.evaluation import generate_cases
from forgeai.runtime import AgentRunner
from forgeai.judging import judge
from forgeai.optimization import optimize
from forgeai.reporting import write_json,report
from forgeai.llm.provider import get_provider,LLMError,last_provider_error
from forgeai.config import runtime_diagnostic
def run_factory(brief:str,docs:str,output:str,interactive:bool=False):
    out=Path(output); out.mkdir(parents=True,exist_ok=True); (out/'input').mkdir(exist_ok=True); (out/'input'/'brief.txt').write_text(brief,encoding='utf-8')
    status=runtime_diagnostic(); provider_error=None
    if status["selected_provider"] not in {"fallback","deterministic"}:
        try: get_provider()
        except LLMError as exc: provider_error=str(exc)
    chunks,inventory=ingest(docs); requirements,questions=analyze_brief(brief,inventory,interactive); grounding=check_groundability(requirements,chunks,[]); agent=generate_agent(requirements,grounding); cases=generate_cases(chunks,requirements,agent)
    write_json(out/'requirements.json',requirements); write_json(out/'clarification_questions.json',questions); write_json(out/'document_inventory.json',[x.model_dump() for x in inventory]); write_json(out/'groundability.json',grounding); write_json(out/'agent_definition.json',agent); write_json(out/'evals.json',[x.model_dump() for x in cases])
    category_counts={category:sum(c.category==category for c in cases) for category in sorted({c.category for c in cases})}
    def evaluate():
        runner=AgentRunner(agent,chunks)
        return [judge(c,runner.ask(c.question)) for c in cases],runner.llm_calls,runner.retrieval_method,runner.embedding_model
    baseline_results,llm_calls,retrieval_method,embedding_model=evaluate()
    baseline_score=sum(r.passed for r in baseline_results)/max(1,len(baseline_results))
    write_json(out/'baseline_scorecard.json',{"score":baseline_score,"results":[r.model_dump() for r in baseline_results]})
    iterations=[]; results=baseline_results; prior=baseline_score
    for i in range(1,4):
        if prior >= .85:
            break
        plan=optimize(agent,results,i,prior)
        if not plan.changes:
            break
        results,iteration_llm_calls,retrieval_method,embedding_model=evaluate(); llm_calls+=iteration_llm_calls
        plan.score=sum(r.passed for r in results)/max(1,len(results))
        iterations.append(plan)
        write_json(out/'iterations'/f'iteration_{i}.json',{"log":plan.model_dump(),"results":[r.model_dump() for r in results]})
        if plan.score <= prior:
            plan.stop_reason="no meaningful improvement after rerun"
            write_json(out/'iterations'/f'iteration_{i}.json',{"log":plan.model_dump(),"results":[r.model_dump() for r in results]})
            break
        prior=plan.score
        if prior >= .85:
            plan.stop_reason="target threshold reached after rerun"
            write_json(out/'iterations'/f'iteration_{i}.json',{"log":plan.model_dump(),"results":[r.model_dump() for r in results]})
            break
        if plan.stop_reason:
            break
    llm_judge_calls=sum(r.llm_judged for r in results)
    configured_provider=os.getenv("FORGEAI_LLM_PROVIDER","fallback").lower()
    active_provider=configured_provider if llm_calls or llm_judge_calls else "fallback"
    generation_model=(os.getenv("FORGEAI_GEMINI_MODEL","gemini-3.5-flash") if active_provider=="gemini" else os.getenv("FORGEAI_MODEL","llama3.2:3b")) if llm_calls else "extractive deterministic fallback"
    execution={"mode":"GENAI" if llm_calls or llm_judge_calls or retrieval_method!="local-tfidf" else "FALLBACK","provider":active_provider,"configured_provider":configured_provider,"fallback_reason":provider_error or last_provider_error() or ("No successful LLM call; see provider configuration/model access" if configured_provider not in {"fallback","deterministic"} and not (llm_calls or llm_judge_calls) else None),"retrieval_method":retrieval_method,"embedding_model":embedding_model,"generation_model":generation_model,"judge_method":f"hybrid deterministic + {active_provider} semantic judge" if llm_judge_calls else "deterministic evidence/fact/refusal/citation/tool checks","llm_as_judge":bool(llm_judge_calls),"llm_generation_calls":llm_calls,"llm_judge_calls":llm_judge_calls,"deterministic_checks":["grounding","expected fact coverage","refusal correctness","incorrect refusal","citation/source correctness","tool correctness"]}
    write_json(out/'execution.json',execution); write_json(out/'eval_summary.json',{"total":len(cases),"category_counts":category_counts})
    write_json(out/'final_scorecard.json',{"baseline_score":baseline_score,"score":prior,"optimization_iterations":len(iterations),"category_counts":category_counts,"results":[r.model_dump() for r in results]}); report(out/'quality_report.md',brief,requirements,inventory,grounding,agent,cases,iterations,results,baseline_score,execution,category_counts)
    return {"output":str(out),"baseline_score":baseline_score,"score":prior,"iterations":len(iterations),"cases":len(cases),"category_counts":category_counts,"questions":questions,"execution":execution}

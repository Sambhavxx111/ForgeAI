from forgeai.schemas import EvaluationCase,AgentResponse,JudgeResult
def judge(case:EvaluationCase,response:AgentResponse)->JudgeResult:
    answer=response.answer.lower(); source_ok=not case.expected_sources or all(any(s.lower() in got.lower() for got in response.sources) for s in case.expected_sources)
    facts=[f.lower()[:35] for f in case.expected_key_facts]; fact_score=1.0 if not facts else sum(f in answer for f in facts)/len(facts)
    refusal=1.0 if response.refused==case.should_refuse else 0.0
    grounding=1.0 if not case.expected_sources else (1.0 if source_ok and (response.refused or response.sources) else 0.0)
    tool_ok=1.0 if not case.required_tool or response.tool_used==case.required_tool else 0.0
    passed=refusal==1 and grounding==1 and fact_score>=0.5 and tool_ok==1
    if passed: failure=None; reason="Deterministic evidence, fact, and refusal checks passed."
    elif case.required_tool and tool_ok==0: failure="TOOL_EXECUTION_ERROR"; reason="Required selected tool was not used correctly."
    elif case.should_refuse and not response.refused: failure="HALLUCINATION"; reason="Unsupported prompt was not refused."
    elif not response.refused and not source_ok: failure="RETRIEVAL_MISS"; reason="Expected source was not retrieved."
    elif not case.should_refuse and response.refused: failure="WRONG_REFUSAL"; reason="Answerable case was refused."
    else: failure="INSUFFICIENT_GROUNDING"; reason="Expected facts were not sufficiently covered."
    return JudgeResult(case_id=case.id,passed=passed,scores={"grounding":grounding,"fact_coverage":fact_score,"refusal":refusal,"citation":grounding,"tool":tool_ok},failure_category=failure,reason=reason)

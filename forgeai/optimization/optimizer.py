from collections import Counter
from forgeai.schemas import AgentDefinition,JudgeResult,IterationLog
def optimize(agent:AgentDefinition,results:list[JudgeResult],iteration:int,previous:float)->IterationLog:
    failures=Counter(r.failure_category for r in results if r.failure_category); changes=[]
    if failures.get("RETRIEVAL_MISS"):
        old=agent.retrieval.top_k; agent.retrieval.top_k=min(12,old+2); changes.append({"cause":"RETRIEVAL_MISS","field":"top_k","old":old,"new":agent.retrieval.top_k,"justification":"Broaden evidence recall within configured bounds."})
    if failures.get("HALLUCINATION"):
        old=agent.hallucination_handling; agent.hallucination_handling="Refuse unless retrieved evidence directly supports every factual claim."; changes.append({"cause":"HALLUCINATION","field":"hallucination_handling","old":old,"new":agent.hallucination_handling,"justification":"Strengthen evidence gate."})
    if failures.get("WRONG_REFUSAL"):
        old=agent.retrieval.similarity_threshold; agent.retrieval.similarity_threshold=max(0.02,old-0.03); changes.append({"cause":"WRONG_REFUSAL","field":"similarity_threshold","old":old,"new":agent.retrieval.similarity_threshold,"justification":"Allow weak but potentially relevant evidence."})
    if failures.get("PROMPT_DEFECT"):
        old=agent.ambiguity_handling; agent.ambiguity_handling="Ask the user to describe the material facts and policy area before answering ambiguous requests."; changes.append({"cause":"PROMPT_DEFECT","field":"ambiguity_handling","old":old,"new":agent.ambiguity_handling,"justification":"Make clarification behavior explicit."})
    score=sum(r.passed for r in results)/max(1,len(results)); stop="target threshold reached" if score>=.85 else "no targeted safe change available" if not changes else None
    return IterationLog(iteration=iteration,previous_score=previous,score=score,failures=dict(failures),changes=changes,stop_reason=stop)

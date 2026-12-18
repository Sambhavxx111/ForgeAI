from __future__ import annotations
from forgeai.schemas import AgentDefinition,AgentResponse,DocumentChunk
from forgeai.retrieval import build_retriever
from forgeai.retrieval.index import tokens
from forgeai.tools import run_tool
import re
from forgeai.llm.provider import get_provider,LLMError
class AgentRunner:
    """Generic evidence-first runner. A configured LLM can replace extractive synthesis."""
    def __init__(self, agent:AgentDefinition,chunks:list[DocumentChunk]):
        self.agent=agent; self.retriever,self.retrieval_method,self.embedding_model=build_retriever(chunks); self.llm_calls=0
    def ask(self,question:str)->AgentResponse:
        lower=question.lower()
        if "my situation" in lower or "what policy applies" in lower:
            return AgentResponse(answer="Please describe the relevant situation and policy area so I can locate the applicable documented rule.",refused=False)
        # Tool routing is capability-based and only considers tools present in the
        # generated definition. Document retrieval remains the factual authority.
        if "current_date" in self.agent.selected_tools and ("today" in lower or "current date" in lower):
            result=run_tool("current_date")
            return AgentResponse(answer=f"Current date: {result['date']}",tool_used="current_date")
        if "calculator" in self.agent.selected_tools:
            expression=re.search(r"(?:calculate|compute|what is)\s+([0-9+*/().\s-]+)",lower)
            if expression:
                try:
                    result=run_tool("calculator",expression=expression.group(1).strip())
                    return AgentResponse(answer=f"Calculation result: {result['result']}",tool_used="calculator")
                except (ValueError, ZeroDivisionError):
                    pass
        hits=self.retriever.search(question,self.agent.retrieval.top_k,self.agent.retrieval.similarity_threshold)
        if not hits: return AgentResponse(answer="I can’t answer that from the supplied documents.",refused=True)
        evidence=" ".join(c.text for c in hits); sources=[f"{c.filename}:{c.chunk_id}" for c in hits]
        if "directly supports every factual claim" in self.agent.hallucination_handling:
            meaningful={token for token in tokens(question) if len(token)>3}
            evidence_terms=set(tokens(evidence))
            if len(meaningful & evidence_terms)<2:
                return AgentResponse(answer="I can’t answer that from the supplied documents.",refused=True)
        try:
            provider=get_provider()
        except LLMError:
            provider=None
        if provider and provider.name != "fallback":
            try:
                prompt=("Answer only from the evidence below. Return a concise answer and the exact supplied source IDs. "
                        "Set refused true if evidence is insufficient. Do not add facts.\n"
                        f"Question: {question}\nEvidence:\n{evidence[:6000]}\nAllowed sources: {sources}")
                generated=provider.structured(prompt,AgentResponse)
                if set(generated.sources).issubset(set(sources)) and generated.answer:
                    self.llm_calls+=1
                    return generated
            except Exception:
                # Preserve evidence-first availability when a configured local
                # model is down or returns invalid structured output.
                pass
        # Deterministic fallback intentionally quotes evidence rather than inventing an answer.
        answer=evidence[:1200]+" " + " ".join(f"[{s}]" for s in sources)
        return AgentResponse(answer=answer,sources=sources,refused=False)

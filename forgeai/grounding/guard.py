from __future__ import annotations
from forgeai.schemas import Requirements,DocumentChunk,GroundabilityItem,GroundabilityReport
from forgeai.retrieval.index import tokens
import os


def check_groundability(req:Requirements,chunks:list[DocumentChunk], available_tools:list[str])->GroundabilityReport:
    corpus=" ".join(c.text for c in chunks).lower(); out=[]
    for cap in req.expected_capabilities:
        terms=[t for t in tokens(cap) if len(t)>2]; matches=[c.filename for c in chunks if any(t in (c.text+" "+c.filename.replace("_"," ")).lower() for t in terms)]
        tool_match=any(t in " ".join(available_tools) for t in terms)
        status="SUPPORTED" if len(set(matches))>=1 and len(terms)<=2 else "PARTIALLY_SUPPORTED" if matches or tool_match else "UNSUPPORTED"
        out.append(GroundabilityItem(capability=cap,status=status,evidence=sorted(set(matches))[:4],reason="Relevant terms found in supplied sources." if matches else "No relevant document evidence found.",recommendation="Answer only with citations." if status=="SUPPORTED" else "Qualify answer and request more evidence." if status=="PARTIALLY_SUPPORTED" else "Refuse factual claims or add an authoritative source."))
    mode=os.getenv("FORGEAI_LLM_PROVIDER", "fallback").lower()
    # The deterministic analysis is intentionally retained as a reliable
    # fallback. An LLM is only described as used after a successful call.
    if mode in {"fallback", "deterministic"}:
        return GroundabilityReport(items=out,overall_notes=["Fallback mode: deterministic lexical groundability analysis."])
    try:
        from forgeai.llm.provider import get_provider, GroundabilityAssessment
        prompt="""Assess whether each capability is supported by the supplied document excerpts.
Return only the requested JSON. A capability is SUPPORTED only when direct evidence exists;
PARTIALLY_SUPPORTED when evidence is incomplete; otherwise UNSUPPORTED.
Capabilities: {caps}\nDocuments:\n{docs}""".format(caps=req.expected_capabilities,docs="\n".join(f"{c.filename}: {c.text[:900]}" for c in chunks[:20]))
        assessment=get_provider().structured(prompt, GroundabilityAssessment)
        validated=[]
        filenames={c.filename for c in chunks}
        for item in assessment.items:
            evidence=[name for name in item.evidence if name in filenames]
            validated.append(GroundabilityItem(capability=item.capability,status=item.status,evidence=evidence,reason=item.reason,recommendation=item.recommendation))
        if {x.capability for x in validated} >= set(req.expected_capabilities):
            return GroundabilityReport(items=validated,overall_notes=["GenAI mode: Ollama semantic groundability analysis executed; evidence filenames were validated."])
    except Exception as exc:
        return GroundabilityReport(items=out,overall_notes=[f"Fallback mode: Ollama semantic groundability was unavailable ({type(exc).__name__}); deterministic lexical analysis used."])
    return GroundabilityReport(items=out,overall_notes=["Fallback mode: semantic output did not cover every capability; deterministic lexical analysis used."])

from __future__ import annotations
from forgeai.schemas import Requirements,DocumentChunk,GroundabilityItem,GroundabilityReport
from forgeai.retrieval.index import tokens
def check_groundability(req:Requirements,chunks:list[DocumentChunk], available_tools:list[str])->GroundabilityReport:
    corpus=" ".join(c.text for c in chunks).lower(); out=[]
    for cap in req.expected_capabilities:
        terms=[t for t in tokens(cap) if len(t)>2]; matches=[c.filename for c in chunks if any(t in c.text.lower() for t in terms)]
        tool_match=any(t in " ".join(available_tools) for t in terms)
        status="SUPPORTED" if len(set(matches))>=1 and len(terms)<=2 else "PARTIALLY_SUPPORTED" if matches or tool_match else "UNSUPPORTED"
        out.append(GroundabilityItem(capability=cap,status=status,evidence=sorted(set(matches))[:4],reason="Relevant terms found in supplied sources." if matches else "No relevant document evidence found.",recommendation="Answer only with citations." if status=="SUPPORTED" else "Qualify answer and request more evidence." if status=="PARTIALLY_SUPPORTED" else "Refuse factual claims or add an authoritative source."))
    return GroundabilityReport(items=out,overall_notes=["Groundability is lexical and conservative; semantic review is recommended for ambiguous concepts."])

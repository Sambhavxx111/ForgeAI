from __future__ import annotations
import re
from forgeai.llm.provider import get_provider,LLMError
from forgeai.schemas import Requirements, DocumentInventory
def analyze_brief(brief:str, inventory:list[DocumentInventory], interactive:bool=False)->tuple[Requirements,list[str]]:
    sentences=[s.strip() for s in re.split(r"[.!?]+",brief) if s.strip()]; obj=sentences[0] if sentences else brief
    name=" ".join(re.findall(r"[A-Za-z]+",brief)[:5]).title()+" Agent"
    lower=brief.lower(); audience="general users"
    for role in ["employees","staff","customers","operations staff","managers","students"]:
        if role in lower: audience=role; break
    # Keep requirements as answerable concepts, not clauses copied from a brief.
    # Document names supply useful generic hints when the brief is terse.
    known=["leave policies","attendance policies","work-from-home policies","remote-work policies","procurement policies","supplier guidelines","parts catalog","cost estimation","pricing","inventory","compliance","deadlines"]
    haystack=(brief+" "+" ".join(x.filename.replace("_"," ") for x in inventory)).lower().replace("-"," ")
    topics=[]
    for topic in known:
        terms=[word for word in re.findall(r"[a-z]+",topic) if len(word)>3 and word not in {"policies","guidelines"}]
        if terms and all(word in haystack for word in terms):
            topics.append(topic)
    if not topics:
        cleaned=re.sub(r"\b(build|create|an?|assistant|for|that|answers?|questions?|about|using|our|documents?)\b", " ", obj.lower())
        topics=[re.sub(r"\s+", " ", cleaned).strip(" ,.-")] if cleaned.strip(" ,.-") else ["document-grounded questions"]
    topics=list(dict.fromkeys(topics))[:6]
    types=sorted({x.document_type for x in inventory})
    req=Requirements(agent_name=name,objective=obj,scope=topics,target_audience=audience,tone="clear, concise, and professional",must_answer_topics=topics,must_refuse_topics=["facts not supported by supplied documents","requests outside the stated scope"],expected_capabilities=topics,required_document_types=types,tool_requirements=[],constraints=["Cite supplied evidence","Do not invent facts"],assumptions=["Documents are the authoritative knowledge source","Unattended defaults were inferred from the brief"],groundability_notes=[f"{len(inventory)} document(s) inspected"])
    questions=[]
    if not inventory: questions.append("No documents were supplied. What authoritative sources should the agent use?")
    if len(brief.split())<8: questions.append("Who is the intended audience and what decisions may the assistant make?")
    if "date" in lower or "today" in lower: questions.append("Should answers use a live current-date tool or only document dates?")
    try:
        provider=get_provider()
        if provider.name != "fallback":
            prompt=f"Extract concise structured requirements for a document-grounded assistant. Normalize scope into semantic concepts, not copied clauses. Brief: {brief}\nDocument inventory: {[x.model_dump() for x in inventory]}"
            semantic=provider.structured(prompt,Requirements)
            semantic.required_document_types=types
            semantic.constraints=list(dict.fromkeys(semantic.constraints+["Cite supplied evidence","Do not invent facts"]))
            return semantic,questions[:5]
    except LLMError:
        pass
    return req,questions[:5]

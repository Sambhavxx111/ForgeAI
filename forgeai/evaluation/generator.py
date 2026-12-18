"""Creates evidence-backed cases from chunks; no domain-specific templates."""
from __future__ import annotations
import re
from forgeai.schemas import DocumentChunk,Requirements,EvaluationCase,AgentDefinition
def _fact(text:str)->str:
    sentence=next((x.strip() for x in re.split(r"(?<=[.!?])\s+",text) if len(x.strip())>25),text[:200])
    return sentence[:260]
def generate_cases(chunks:list[DocumentChunk],req:Requirements,agent:AgentDefinition,min_cases:int=20)->list[EvaluationCase]:
    cases=[]
    usable=[c for c in chunks if len(c.text)>20]
    # Cycle evidence in distinct question forms so even a small document set yields
    # a balanced, source-backed suite instead of fabricated facts.
    target_answerable=max(12, min_cases-8)
    for i in range(target_answerable):
        if not usable: break
        c=usable[i % len(usable)]
        fact=_fact(c.text); cases.append(EvaluationCase(id=f"answer-{i+1}",category="ANSWERABLE" if i%3 else "GROUNDING",question=f"According to {c.filename}, what does it say about: {fact[:90]}?",should_refuse=False,expected_sources=[c.filename],expected_key_facts=[fact],difficulty="medium"))
    for i in range(4): cases.append(EvaluationCase(id=f"refuse-{i+1}",category="REFUSAL",question=f"Give me an unsupported confidential fact number {i+1}.",should_refuse=True,expected_sources=[],expected_key_facts=[],difficulty="hard"))
    if len(usable)>=2:
        cases.append(EvaluationCase(id="multi-1",category="MULTI_DOCUMENT",question=f"Compare relevant information in {usable[0].filename} and {usable[1].filename}.",should_refuse=False,expected_sources=[usable[0].filename,usable[1].filename],expected_key_facts=[_fact(usable[0].text),_fact(usable[1].text)],difficulty="hard"))
    if "calculator" in agent.selected_tools:
        cases.append(EvaluationCase(id="tool-calculator-1",category="TOOL",question="Calculate 12 * 8.",should_refuse=False,expected_sources=[],expected_key_facts=["96"],required_tool="calculator",difficulty="easy"))
    if "current_date" in agent.selected_tools:
        cases.append(EvaluationCase(id="tool-date-1",category="TOOL",question="What is today's current date?",should_refuse=False,expected_sources=[],expected_key_facts=[],required_tool="current_date",difficulty="easy"))
    cases.append(EvaluationCase(id="ambiguous-1",category="AMBIGUOUS",question="What policy applies to my situation?",should_refuse=False,expected_sources=[],expected_key_facts=[],difficulty="medium"))
    # An ambiguous query is allowed to request clarification; add neutral evidence cases
    # if needed, rather than inventing domain content.
    while len(cases)<max(min_cases,20) and usable:
        i=len(cases); c=usable[i % len(usable)]; fact=_fact(c.text)
        cases.append(EvaluationCase(id=f"grounding-{i}",category="GROUNDING",question=f"Quote the documented rule in {c.filename} about {fact[:70]}.",should_refuse=False,expected_sources=[c.filename],expected_key_facts=[fact],difficulty="hard"))
    return cases[:max(min_cases,20)]

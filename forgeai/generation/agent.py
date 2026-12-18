from forgeai.schemas import Requirements,GroundabilityReport,AgentDefinition,RetrievalConfig
from forgeai.tools import select_tools
from forgeai.llm.provider import get_provider,LLMError
def generate_agent(req:Requirements,grounding:GroundabilityReport)->AgentDefinition:
    tools,log=select_tools(req); unsupported=[x.capability for x in grounding.items if x.status=="UNSUPPORTED"]
    prompt=f"You are {req.agent_name}. Objective: {req.objective}. Audience: {req.target_audience}. Tone: {req.tone}. Answer only from retrieved evidence. Cite every factual response using [filename:chunk_id]. If evidence is insufficient, say so plainly and ask for a source. Never fabricate facts. Refuse requests outside scope or unsupported factual areas: {', '.join(unsupported) or 'none identified'}. Ask one concise clarification for ambiguous requests."
    fallback=AgentDefinition(agent_name=req.agent_name,description=req.objective,system_prompt=prompt,scope=req.scope,refusal_policy=req.must_refuse_topics,tone=req.tone,retrieval=RetrievalConfig(),selected_tools=tools,tool_selection_log=log,output_contract={"answer":"string","sources":"list[filename:chunk_id]","refused":"boolean","tool_used":"string|null"},grounding_instructions=["Use retrieved evidence only","Cite source chunks","State insufficiency when evidence is absent"],citation_requirements=["Citation format [filename:chunk_id]"],hallucination_handling="Refuse unsupported factual claims instead of guessing.",ambiguity_handling="Ask a clarification when material ambiguity remains.")
    try:
        provider=get_provider()
        if provider.name != "fallback":
            semantic=provider.structured(f"Create a safe declarative agent definition from requirements {req.model_dump()} and groundability {grounding.model_dump()}. Use only these tools: {tools}.",AgentDefinition)
            semantic.selected_tools=[tool for tool in semantic.selected_tools if tool in tools]
            semantic.tool_selection_log=log
            return semantic
    except LLMError:
        pass
    return fallback

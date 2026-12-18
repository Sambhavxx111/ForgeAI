"""Validated contracts shared by every ForgeAI stage."""
from __future__ import annotations
from typing import Any, Literal
from pydantic import BaseModel, Field

class DocumentChunk(BaseModel):
    chunk_id: str; text: str; filename: str; document_type: str; location: str = ""; metadata: dict[str, Any] = Field(default_factory=dict)
class DocumentInventory(BaseModel):
    filename: str; document_type: str; chunks: int; summary: str; warnings: list[str] = Field(default_factory=list)
class Requirements(BaseModel):
    agent_name: str; objective: str; scope: list[str]; target_audience: str; tone: str
    must_answer_topics: list[str]; must_refuse_topics: list[str]; expected_capabilities: list[str]
    required_document_types: list[str]; tool_requirements: list[str]; constraints: list[str]
    assumptions: list[str]; groundability_notes: list[str]
class GroundabilityItem(BaseModel):
    capability: str; status: Literal["SUPPORTED", "PARTIALLY_SUPPORTED", "UNSUPPORTED"]; evidence: list[str]; reason: str; recommendation: str
class GroundabilityReport(BaseModel):
    items: list[GroundabilityItem]; overall_notes: list[str] = Field(default_factory=list)
class ToolDefinition(BaseModel):
    name: str; description: str; use_cases: list[str]; input_schema: dict[str, Any]; output_schema: dict[str, Any]
class RetrievalConfig(BaseModel):
    chunk_size: int = Field(default=700, ge=150, le=1600); chunk_overlap: int = Field(default=100, ge=0, le=400)
    top_k: int = Field(default=4, ge=1, le=12); similarity_threshold: float = Field(default=0.12, ge=0, le=1); embedding_model: str = "local-tfidf"
class AgentDefinition(BaseModel):
    agent_name: str; description: str; system_prompt: str; scope: list[str]; refusal_policy: list[str]; tone: str
    retrieval: RetrievalConfig; selected_tools: list[str]; tool_selection_log: list[dict[str, str]]; output_contract: dict[str, Any]
    grounding_instructions: list[str]; citation_requirements: list[str]; hallucination_handling: str; ambiguity_handling: str
class EvaluationCase(BaseModel):
    id: str; category: Literal["ANSWERABLE", "REFUSAL", "AMBIGUOUS", "MULTI_DOCUMENT", "GROUNDING", "TOOL"]
    question: str; should_refuse: bool; expected_sources: list[str]; expected_key_facts: list[str]; required_tool: str | None = None; difficulty: str = "medium"
class AgentResponse(BaseModel):
    answer: str; sources: list[str] = Field(default_factory=list); tool_used: str | None = None; refused: bool = False
class JudgeResult(BaseModel):
    case_id: str; passed: bool; scores: dict[str, float]; failure_category: str | None = None; reason: str; llm_judged: bool = False
class IterationLog(BaseModel):
    iteration: int; previous_score: float; score: float; failures: dict[str, int]; changes: list[dict[str, Any]]; stop_reason: str | None = None

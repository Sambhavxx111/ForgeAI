"""Small provider boundary for validated JSON LLM calls."""
from __future__ import annotations
import json, os
from typing import TypeVar, Type
import requests
from pydantic import BaseModel
from typing import Literal
T=TypeVar('T',bound=BaseModel)
class LLMError(RuntimeError): pass
class SemanticGroundabilityItem(BaseModel):
    capability: str
    status: Literal['SUPPORTED','PARTIALLY_SUPPORTED','UNSUPPORTED']
    evidence: list[str]
    reason: str
    recommendation: str
class GroundabilityAssessment(BaseModel):
    items: list[SemanticGroundabilityItem]
class SemanticJudgeAssessment(BaseModel):
    grounded: bool
    fact_coverage: bool
    refusal_correct: bool
    hallucination_detected: bool
    reason: str
class OllamaProvider:
    def __init__(self,model:str|None=None,url:str|None=None): self.model=model or os.getenv('FORGEAI_MODEL','llama3.2:3b'); self.url=(url or os.getenv('FORGEAI_OLLAMA_URL','http://localhost:11434')).rstrip('/')
    def structured(self,prompt:str,schema:Type[T],retries:int=2)->T:
        error=None
        for _ in range(retries+1):
            try:
                response=requests.post(self.url+'/api/generate',json={'model':self.model,'prompt':prompt+'\nReturn JSON only matching this schema: '+json.dumps(schema.model_json_schema()),'stream':False,'format':'json','options':{'temperature':0}},timeout=90); response.raise_for_status()
                return schema.model_validate_json(response.json()['response'])
            except Exception as exc: error=exc
        raise LLMError(f'Ollama structured call failed after {retries+1} attempts: {error}')

"""Validated provider boundary for fallback, Ollama, and Google Gemini."""
from __future__ import annotations
import json, os
from abc import ABC, abstractmethod
from typing import Literal, Type, TypeVar
import requests
from pydantic import BaseModel
from forgeai.config import load_project_environment
load_project_environment()

T=TypeVar('T',bound=BaseModel)
class LLMError(RuntimeError): pass
_last_provider_error: str | None = None
def last_provider_error() -> str | None: return _last_provider_error
class LLMProvider(ABC):
    name: str
    model: str | None
    @abstractmethod
    def structured(self,prompt:str,schema:Type[T],retries:int=2)->T: ...
class FallbackProvider(LLMProvider):
    name="fallback"; model=None
    def structured(self,prompt:str,schema:Type[T],retries:int=2)->T: raise LLMError("Fallback provider does not generate LLM output")
class SemanticGroundabilityItem(BaseModel):
    capability: str; status: Literal['SUPPORTED','PARTIALLY_SUPPORTED','UNSUPPORTED']; evidence: list[str]; reason: str; recommendation: str
class GroundabilityAssessment(BaseModel): items: list[SemanticGroundabilityItem]
class SemanticJudgeAssessment(BaseModel):
    grounded: bool; fact_coverage: bool; refusal_correct: bool; hallucination_detected: bool; reason: str
class OllamaProvider(LLMProvider):
    name="ollama"
    def __init__(self,model:str|None=None,url:str|None=None): self.model=model or os.getenv('FORGEAI_MODEL','llama3.2:3b'); self.url=(url or os.getenv('FORGEAI_OLLAMA_URL','http://localhost:11434')).rstrip('/')
    def structured(self,prompt:str,schema:Type[T],retries:int=2)->T:
        error=None
        for _ in range(retries+1):
            try:
                response=requests.post(self.url+'/api/generate',json={'model':self.model,'prompt':prompt+'\nReturn JSON only matching this schema: '+json.dumps(schema.model_json_schema()),'stream':False,'format':'json','options':{'temperature':0}},timeout=90); response.raise_for_status()
                return schema.model_validate_json(response.json()['response'])
            except Exception as exc: error=exc
        global _last_provider_error
        _last_provider_error=f'Ollama structured call failed after {retries+1} attempts: {type(error).__name__}'
        raise LLMError(_last_provider_error)
class GeminiProvider(LLMProvider):
    name="gemini"
    def __init__(self,model:str|None=None,api_key:str|None=None):
        self.model=model or os.getenv('FORGEAI_GEMINI_MODEL','gemini-3.5-flash'); key=api_key if api_key is not None else os.getenv('GEMINI_API_KEY')
        if not key: raise LLMError('GEMINI_API_KEY is required when FORGEAI_LLM_PROVIDER=gemini')
        self.api_key=key
        try:
            from google import genai
            from google.genai import types
        except ImportError as exc: raise LLMError('google-genai is required for Gemini mode') from exc
        self.client=genai.Client(api_key=key); self.types=types
    def structured(self,prompt:str,schema:Type[T],retries:int=2)->T:
        error=None
        for _ in range(retries+1):
            try:
                response=self.client.models.generate_content(model=self.model,contents=prompt,config=self.types.GenerateContentConfig(response_mime_type='application/json',response_json_schema=schema.model_json_schema(),temperature=0))
                if not response.text: raise LLMError('Gemini returned an empty response')
                return schema.model_validate_json(response.text)
            except Exception as exc: error=exc
        code=getattr(error,'code',None) or getattr(error,'status_code',None)
        detail=str(error).replace(self.api_key if hasattr(self,'api_key') else '', '[redacted]')[:300]
        suffix=f' status={code}' if code else ''
        global _last_provider_error
        _last_provider_error=f'Gemini structured call failed after {retries+1} attempts using {self.model}: {type(error).__name__}{suffix}: {detail}'
        raise LLMError(_last_provider_error)
def get_provider(name:str|None=None)->LLMProvider:
    selected=(name or os.getenv('FORGEAI_LLM_PROVIDER','fallback')).lower()
    if selected in {'fallback','deterministic'}: return FallbackProvider()
    if selected=='ollama': return OllamaProvider()
    if selected=='gemini': return GeminiProvider()
    raise LLMError(f'Unsupported FORGEAI_LLM_PROVIDER: {selected}')

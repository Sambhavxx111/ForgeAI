from pathlib import Path
from forgeai.ingestion import ingest,chunk_text
from forgeai.intake import analyze_brief
from forgeai.generation import generate_agent
from forgeai.grounding import check_groundability
from forgeai.tools import select_tools
from forgeai.evaluation import generate_cases
from forgeai.optimization import optimize
from forgeai.schemas import JudgeResult
from forgeai.runtime import AgentRunner
from forgeai.judging import judge
from forgeai.tools import run_tool
from forgeai.factory import run_factory
from forgeai.schemas import AgentResponse, EvaluationCase
import pytest
from forgeai.llm.provider import GeminiProvider,FallbackProvider,get_provider,LLMError
from forgeai.config import ENV_FILE,runtime_diagnostic

@pytest.fixture(autouse=True)
def deterministic_test_mode(monkeypatch):
    """Tests never spend a real user's Gemini quota from a local .env file."""
    monkeypatch.setenv('FORGEAI_LLM_PROVIDER','fallback')
    monkeypatch.delenv('FORGEAI_LLM_JUDGE',raising=False)
def test_chunking(): assert len(chunk_text('a '*100,20,5)) > 1
def test_ingestion(tmp_path):
    (tmp_path/'x.txt').write_text('Policy allows leave.')
    chunks,inv=ingest(tmp_path); assert chunks and inv[0].filename=='x.txt'
def test_ingestion_rejects_invalid_chunking_and_keeps_paths_relative(tmp_path):
    nested=tmp_path/'nested'; nested.mkdir(); (nested/'x.txt').write_text('documented fact '*100)
    with pytest.raises(ValueError): chunk_text('text', 10, 10)
    chunks,_=ingest(tmp_path,chunk_size=20,overlap=5)
    assert chunks[0].metadata['path']=='nested/x.txt'
    assert len({c.chunk_id for c in chunks})==len(chunks)
def test_tool_selection_and_schemas(tmp_path):
    req,_=analyze_brief('Estimate order cost for operations staff.',[])
    req.expected_capabilities=['calculate total cost']; tools,_=select_tools(req); assert 'calculator' in tools
def test_eval_and_optimizer(tmp_path):
    (tmp_path/'x.md').write_text('Annual leave is 18 days. Submit requests early.')
    chunks,inv=ingest(tmp_path); req,_=analyze_brief('Answer leave questions for employees.',inv); ground=check_groundability(req,chunks,[]); agent=generate_agent(req,ground); cases=generate_cases(chunks,req,agent); assert len(cases)>=20
    result=JudgeResult(case_id='x',passed=False,scores={},failure_category='RETRIEVAL_MISS',reason='x'); log=optimize(agent,[result],1,0); assert agent.retrieval.top_k==6 and log.changes
def test_runner_handles_multi_source_and_ambiguity(tmp_path):
    (tmp_path/'leave.md').write_text('Employees receive 18 annual leave days.')
    (tmp_path/'remote.md').write_text('Remote work requires manager approval.')
    chunks,inv=ingest(tmp_path); req,_=analyze_brief('Answer employee policy questions.',inv); agent=generate_agent(req,check_groundability(req,chunks,[])); runner=AgentRunner(agent,chunks)
    response=runner.ask('Compare leave.md and remote.md.'); assert {'leave.md','remote.md'} <= {s.split(':')[0] for s in response.sources}
    assert not runner.ask('What policy applies to my situation?').refused
def test_tools_and_refusal_judging(tmp_path):
    assert run_tool('calculator',expression='12 * 8')['result']==96
    assert run_tool('calculator',expression='-12 + 8')['result']==-4
    with pytest.raises(ValueError): run_tool('calculator',expression='10 ** 99')
    (tmp_path/'a.txt').write_text('Only documented policy evidence may be used.')
    chunks,inv=ingest(tmp_path); req,_=analyze_brief('Calculate total cost.',inv); req.expected_capabilities=['calculate total cost']; agent=generate_agent(req,check_groundability(req,chunks,[])); response=AgentRunner(agent,chunks).ask('Calculate 12 * 8')
    assert response.tool_used=='calculator'
def test_factory_writes_artifacts(tmp_path):
    docs=tmp_path/'docs'; docs.mkdir(); (docs/'policy.txt').write_text('Policy allows two remote days each week.')
    out=tmp_path/'run'; result=run_factory('Answer remote-work policy questions.',str(docs),str(out))
    assert result['cases']>=20
    for file in ['requirements.json','document_inventory.json','groundability.json','agent_definition.json','evals.json','baseline_scorecard.json','eval_summary.json','execution.json','final_scorecard.json','quality_report.md']:
        assert (out/file).exists()
    scorecard=(out/'final_scorecard.json').read_text()
    assert 'baseline_score' in scorecard and 'optimization_iterations' in scorecard
def test_evaluations_do_not_embed_expected_answers_and_have_categories(tmp_path):
    (tmp_path/'one.md').write_text('Staff must submit requests five days before travel.')
    (tmp_path/'two.md').write_text('Managers approve travel budgets before booking.')
    chunks,inventory=ingest(tmp_path); req,_=analyze_brief('Answer travel policy questions.',inventory)
    agent=generate_agent(req,check_groundability(req,chunks,[])); cases=generate_cases(chunks,req,agent)
    assert len(cases)>=20
    assert {'ANSWERABLE','REFUSAL','AMBIGUOUS','MULTI_DOCUMENT','GROUNDING'} <= {c.category for c in cases}
    for case in cases:
        for fact in case.expected_key_facts:
            assert fact not in case.question
def test_judge_rejects_bad_citation_and_optimizer_reacts_to_real_failure(tmp_path):
    case=EvaluationCase(id='citation',category='ANSWERABLE',question='What is the rule?',should_refuse=False,expected_sources=['policy.md'],expected_key_facts=['Annual leave is 18 days.'])
    result=judge(case,AgentResponse(answer='Annual leave is 18 days.',sources=['policy.md:1']))
    assert not result.passed and result.failure_category=='INSUFFICIENT_GROUNDING'
    (tmp_path/'policy.md').write_text('Annual leave is 18 days.')
    chunks,inventory=ingest(tmp_path); req,_=analyze_brief('Answer leave policies.',inventory); agent=generate_agent(req,check_groundability(req,chunks,[]))
    failure=JudgeResult(case_id='x',passed=False,scores={},failure_category='RETRIEVAL_MISS',reason='controlled failure')
    log=optimize(agent,[failure],1,0.0)
    assert log.changes and agent.retrieval.top_k==6
def test_provider_selection_and_gemini_structured_validation(monkeypatch):
    monkeypatch.setenv('FORGEAI_LLM_PROVIDER','fallback'); assert isinstance(get_provider(),FallbackProvider)
    monkeypatch.setenv('FORGEAI_LLM_PROVIDER','gemini'); monkeypatch.delenv('GEMINI_API_KEY',raising=False)
    with pytest.raises(LLMError): get_provider()
    class Response: text='{"grounded": true, "fact_coverage": true, "refusal_correct": true, "hallucination_detected": false, "reason": "ok"}'
    class Models:
        def generate_content(self,**kwargs): return Response()
    provider=GeminiProvider.__new__(GeminiProvider); provider.model='test-model'; provider.client=type('Client',(),{'models':Models()})(); provider.types=type('Types',(),{'GenerateContentConfig':lambda **kwargs: kwargs})
    from forgeai.llm.provider import SemanticJudgeAssessment
    assert provider.structured('test',SemanticJudgeAssessment).grounded
    provider.client.models.generate_content=lambda **kwargs:type('Response',(),{'text':'{}'})()
    with pytest.raises(LLMError): provider.structured('test',SemanticJudgeAssessment,retries=0)
def test_safe_project_root_configuration(monkeypatch):
    assert ENV_FILE.name=='.env'
    monkeypatch.delenv('GEMINI_API_KEY',raising=False)
    status=runtime_diagnostic()
    assert {'env_found','gemini_key_loaded','selected_provider','gemini_model','google_genai_available','sentence_transformers_available','faiss_available'} <= status.keys()
    assert 'GEMINI_API_KEY' not in str(status)
def test_hallucination_optimizer_changes_fallback_runtime(tmp_path):
    (tmp_path/'policy.txt').write_text('Employees submit an expense number after approved travel.')
    chunks,inventory=ingest(tmp_path); req,_=analyze_brief('Answer travel policy questions.',inventory); agent=generate_agent(req,check_groundability(req,chunks,[]))
    from forgeai.runtime import AgentRunner
    question='Give the number.'
    before=AgentRunner(agent,chunks).ask(question)
    log=optimize(agent,[JudgeResult(case_id='controlled',passed=False,scores={},failure_category='HALLUCINATION',reason='controlled')],1,0)
    after=AgentRunner(agent,chunks).ask(question)
    assert log.changes and not before.refused and after.refused

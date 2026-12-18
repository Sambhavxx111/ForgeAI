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
def test_chunking(): assert len(chunk_text('a '*100,20,5)) > 1
def test_ingestion(tmp_path):
    (tmp_path/'x.txt').write_text('Policy allows leave.')
    chunks,inv=ingest(tmp_path); assert chunks and inv[0].filename=='x.txt'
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
    (tmp_path/'a.txt').write_text('Only documented policy evidence may be used.')
    chunks,inv=ingest(tmp_path); req,_=analyze_brief('Calculate total cost.',inv); req.expected_capabilities=['calculate total cost']; agent=generate_agent(req,check_groundability(req,chunks,[])); response=AgentRunner(agent,chunks).ask('Calculate 12 * 8')
    assert response.tool_used=='calculator'
def test_factory_writes_artifacts(tmp_path):
    docs=tmp_path/'docs'; docs.mkdir(); (docs/'policy.txt').write_text('Policy allows two remote days each week.')
    out=tmp_path/'run'; result=run_factory('Answer remote-work policy questions.',str(docs),str(out))
    assert result['cases']>=20
    for file in ['requirements.json','document_inventory.json','groundability.json','agent_definition.json','evals.json','final_scorecard.json','quality_report.md']:
        assert (out/file).exists()

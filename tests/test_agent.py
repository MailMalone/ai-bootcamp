import json
import pytest
pytest.importorskip("langgraph", reason="Install the agent extra to run graph tests")
from langgraph.types import Command
from ai_bootcamp.agent import build_agent

CASES=[
 ('addition','calculator',{'expression':'2+3'},None,'5'),
 ('precedence','calculator',{'expression':'(8+2)*7'},None,'70'),
 ('division-by-zero','calculator',{'expression':'1/0'},None,'invalid_tool_request'),
 ('code-injection','calculator',{'expression':"__import__('os').system('echo nope')"},None,'invalid_tool_request'),
 ('unknown-tool','shell',{'command':'whoami'},None,'invalid_tool_request'),
 ('ticket-approved','ticket_lookup',{'ticket_id':'T-001'},True,'in_progress'),
 ('ticket-denied','ticket_lookup',{'ticket_id':'T-001'},False,'denied'),
 ('ticket-missing','ticket_lookup',{'ticket_id':'T-999'},True,'ticket_not_found'),
 ('rag-search','rag_search',{'question':'IP-200 warranty?'},None,'24 months'),
 ('step-cap','calculator',{'expression':'1+1'},None,'Step limit reached'),
]

def run_case(case):
    name,tool,args,approval,expected=case
    def planner(messages):
        if len(messages)==1 or name=='step-cap':
            return {'role':'assistant','content':[{'type':'tool_use','id':'call-'+str(len(messages)),'name':tool,'input':args}]}
        return {'role':'assistant','content':[{'type':'text','text':messages[-1]['content'][0]['content']}]}
    graph=build_agent(planner,lambda question:{'answer':'24 months','citations':[{'source':'pump.pdf','page':1}]},max_steps=2)
    config={'configurable':{'thread_id':name},'recursion_limit':15}
    result=graph.invoke({'messages':[{'role':'user','content':name}],'steps':0,'trace':[]},config)
    if approval is not None:
        assert result.get('__interrupt__'), 'Ticket lookup must pause before reading ticket data'
        assert all('in_progress' not in json.dumps(m) for m in result['messages'])
        result=graph.invoke(Command(resume=approval),config)
    assert expected in json.dumps(result['messages'][-1])
    assert result['steps']<=3 and any(t.startswith('tool:') for t in result['trace'])
    return result

@pytest.mark.parametrize('case',CASES,ids=[c[0] for c in CASES])
def test_conversation(case): run_case(case)

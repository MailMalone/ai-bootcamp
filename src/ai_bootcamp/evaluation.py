"""Reproducible local retrieval checks and opt-in live RAGAS evaluation."""
import argparse
import csv
import json
import os
from contextlib import nullcontext
from datetime import UTC, datetime
from pathlib import Path
from time import perf_counter

from dotenv import load_dotenv

from ai_bootcamp.retrieval import ROOT
from ai_bootcamp.rag import RagService, generate


def quote_first(question, contexts):
    """Offline selector fixture; this is not an LLM or a RAGAS judge."""
    return json.dumps({'evidence': [{'id': contexts[0]['id'], 'quote': contexts[0]['text']}]})


def make_groq_judge(**overrides):
    """Keep Groq n=1 while RAGAS requests several independent completions."""
    from langchain_core.rate_limiters import InMemoryRateLimiter
    from langchain_groq import ChatGroq
    from ragas.llms import LangchainLLMWrapper
    from ai_bootcamp.groq_backend import text_model
    options={'model':text_model(),'temperature':0,'timeout':60,'max_retries':5,'max_tokens':4096,
        'rate_limiter':InMemoryRateLimiter(requests_per_second=float(os.getenv('GROQ_JUDGE_RPS','0.14')),
            check_every_n_seconds=0.1,max_bucket_size=1)}
    options.update(overrides)
    # ChatGroq exposes n, but its server accepts only one completion per request.
    # bypass_n makes RAGAS issue separate prompts instead of sending n=3.
    return LangchainLLMWrapper(ChatGroq(**options),bypass_n=True)


def run(live=False, ragas=False):
    load_dotenv()
    if live and not os.getenv('GROQ_API_KEY'):
        raise RuntimeError('Live evaluation requires GROQ_API_KEY.')
    if ragas and not live:
        raise ValueError('--ragas requires --live; no synthetic judge scores are generated.')
    from ai_bootcamp.hybrid import Retriever
    retriever=Retriever()
    cases=list(csv.DictReader((ROOT/'day11/golden_set.csv').open(encoding='utf-8', newline='')))
    client=None
    if all(os.getenv(k) for k in ('LANGFUSE_PUBLIC_KEY','LANGFUSE_SECRET_KEY','LANGFUSE_BASE_URL')):
        from langfuse import get_client
        client=get_client()
        client.auth_check()
    output=[]; trace=[]; samples=[]
    for case in cases:
        started=perf_counter()
        contexts=retriever.retrieve(case['question'])
        # Before: five contexts. Fix: only the strongest evidence-bearing context.
        eligible=[r for r in contexts if r['rerank_score'] >= 0]
        def relevant(row):
            return row['source']==case['source'] and str(row['page'])==case['page'] and case['expected_answer'] in row['text']
        baseline=sum(relevant(r) for r in eligible[:5])/max(1,len(eligible[:5]))
        fixed=sum(relevant(r) for r in eligible[:1])/max(1,len(eligible[:1]))
        scope=client.start_as_current_observation(as_type='span',name='golden-case') if client else nullcontext(None)
        with scope as span:
            result=RagService(lambda q: contexts,generate if live else quote_first,top_k=1).ask(case['question'])
            citation_hit=any(c.source==case['source'] and str(c.page)==case['page'] and case['expected_answer'] in c.quote for c in result.citations)
            record={'id':case['id'],'retrieval_hit_at_3':any(relevant(r) for r in contexts[:3]),
                'context_precision_before':baseline,'context_precision_after':fixed,
                'citation_hit':citation_hit,'refused':result.refused,'latency_ms':round((perf_counter()-started)*1000,1)}
            output.append(record)
            metadata={'case_id':case['id'],'context_count':len(eligible[:1]),'refused':result.refused,'latency_ms':record['latency_ms'],'mode':'live' if live else 'offline-selector'}
            trace.append({'timestamp':datetime.now(UTC).isoformat(),**metadata})
            if span: span.update(output=metadata)
            samples.append({'user_input':case['question'],'response':result.answer,'reference':case['expected_answer'],
                'retrieved_contexts':[r['text'] for r in eligible[:1]]})
    if client: client.flush()
    folder=ROOT/'day11'
    with (folder/'local_results.csv').open('w',newline='',encoding='utf-8') as f:
        writer=csv.DictWriter(f,fieldnames=output[0]); writer.writeheader(); writer.writerows(output)
    (folder/'traces.jsonl').write_text(''.join(json.dumps(r)+'\n' for r in trace),encoding='utf-8')
    summary={k:sum(float(r[k]) for r in output)/len(output) for k in ('retrieval_hit_at_3','context_precision_before','context_precision_after','citation_hit')}
    status={'mode':'live' if live else 'offline-selector','cases':len(cases),'local_metrics':summary,
        'langfuse':'submitted' if client else 'not configured','ragas':'not run'}
    if ragas:
        from ragas import EvaluationDataset, evaluate
        from ragas.run_config import RunConfig
        from ragas.llms import LangchainLLMWrapper
        from ragas.embeddings import LangchainEmbeddingsWrapper
        from ragas.metrics import Faithfulness, AnswerRelevancy, ContextPrecision
        from langchain_groq import ChatGroq
        from langchain_huggingface import HuggingFaceEmbeddings
        from ai_bootcamp.groq_backend import text_model
        judge=make_groq_judge()
        embeddings=LangchainEmbeddingsWrapper(HuggingFaceEmbeddings(model_name='intfloat/multilingual-e5-small'))
        scores=evaluate(EvaluationDataset.from_list(samples),metrics=[Faithfulness(llm=judge),
            AnswerRelevancy(llm=judge,embeddings=embeddings),ContextPrecision(llm=judge)],
            run_config=RunConfig(max_workers=1,timeout=180,max_retries=3),raise_exceptions=True)
        scores.to_pandas().to_csv(folder/'ragas_scores.csv',index=False)
        status['ragas']='completed'
    (folder/'run_status.json').write_text(json.dumps(status,indent=2)+'\n',encoding='utf-8')
    print(json.dumps(status,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--live',action='store_true')
    parser.add_argument('--ragas',action='store_true')
    args=parser.parse_args(); run(args.live,args.ragas)

if __name__=='__main__': main()

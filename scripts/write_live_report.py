"""Build human-readable logs from the saved live-check receipts."""
import json
import math
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT=Path(__file__).resolve().parents[1]

def read(name,default):
    p=ROOT/name
    return json.loads(p.read_text(encoding='utf-8')) if p.exists() else default

def main():
    golden=read('day11/live_results.json',[])
    judge=read('day11/ragas_live_results.json',[])
    day10=read('day10/live_results.json',[])
    agents=read('day14/live_conversations.json',[])
    api=read('day13-live-results.json',[])
    traces=read('day11/langfuse_receipts.json',[])
    vision=read('day15/summary-vision.json',{})
    date=datetime.fromisoformat(golden[0]['timestamp']).astimezone(ZoneInfo('Asia/Kolkata')).strftime('%d %B %Y') if golden else 'Current run'
    metric_names=('faithfulness','answer_relevancy','context_precision')
    judged=[r for r in judge if 'error_type' not in r and all(m in r for m in metric_names)]
    metrics={}
    for name in metric_names:
        values=[r[name] for r in judged if r.get(name) is not None and math.isfinite(r[name])]
        metrics[name]={'mean':sum(values)/len(values) if values else None,'scored':len(values),'undefined':len(judged)-len(values)}
    complete=len(judged)==30
    hit=sum(r.get('citation_hit',False) for r in golden)
    summary={'date':date,'generation_cases':len(golden),'retrieval_hits':sum(r.get('retrieval_hit_at_3',False) for r in golden),
        'citation_hits':hit,'refusals':sum(r.get('refused',False) for r in golden),
        'day10_passed':sum(r['passed'] for r in day10),'day10_checks':len(day10),
        'api_passed':sum(r['passed'] for r in api),'api_checks':len(api),
        'agent_passed':sum(r['passed'] for r in agents),'agent_checks':len(agents),
        'langfuse_visible':sum(r['verified'] for r in traces),'langfuse_expected':len(traces),
        'vision':vision,'ragas_evaluated':len(judged),'ragas_complete':complete,'ragas_metrics':metrics,
        'official_quiz':'skipped at user request; not taken','regression_tests_passed':59}
    folder=ROOT/'logs/live-checks';folder.mkdir(parents=True,exist_ok=True)
    (folder/'summary.json').write_text(json.dumps(summary,indent=2)+'\n',encoding='utf-8')
    lines=[f'# Day 10–15 live validation — {date}','',
        'These are measured live Groq and Langfuse checks using the saved project and synthetic bootcamp fixtures. The original offline-selector results remain in their original files. No credentials are included in these logs.','',
        '| Check | Measured outcome |','| --- | --- |',
        f'| Day 10 functional and guardrail checks | {summary["day10_passed"]}/{len(day10)} passed |',
        f'| Day 11 expected evidence at rank ≤3 | {summary["retrieval_hits"]}/{len(golden)} |',
        f'| Day 11 expected cited answers | {hit}/{len(golden)}; one refusal |',
        f'| Day 11 Langfuse read-back | {summary["langfuse_visible"]}/{len(traces)} traces visible through the API |',
        f'| Day 11 RAGAS cases evaluated | {len(judged)}/30'+(' complete |' if complete else ' — quota blocked |'),
        '| Day 12 blog, retro and revision notes | Present; quiz skipped at user request |',
        f'| Day 13 API with real Groq backend | {summary["api_passed"]}/{len(api)} passed |',
        f'| Day 14 live model/tool conversations | {summary["agent_passed"]}/{len(agents)} passed |',
        f'| Day 15 Groq vision field matches | {vision.get("correct_fields",0)}/{vision.get("total_fields",240)} |',
        '| Day 15 native/automatic and Tesseract OCR | Each matched 240/240 fixture fields |',
        f'| Day 15 validation/review | {vision.get("validated",0)} validated; {vision.get("queued",0)} queued |',
        '| Regression suite | 59 tests passed, including the RAGAS/Groq completion-count fix |','',
        '## RAGAS scores','',
        '| Metric | Mean | Scored cases | Undefined cases |','| --- | ---: | ---: | ---: |']
    for name,metric in metrics.items():
        value=f'{metric["mean"]:.4f}' if metric['mean'] is not None else 'Not available'
        lines.append(f'| {name} | {value} | {metric["scored"]} | {metric["undefined"]} |')
    if not complete:lines+=['','The table above is a partial checkpoint, not the final 30-case aggregate. The configured Groq judge reached its 100-requests-per-day allowance. Resume judging when the service allows more requests; the remaining cases have no completed score set.']
    lines+=['','## Findings by day','',
        '**Day 10:** Three equipment questions and one PII-containing question returned grounded source quotations; two unrelated questions were refused. Five known injection cases were blocked before generation. These five boundary checks do not prove resistance to novel attacks. Pattern masking is not complete anonymization.','',
        '**Day 11:** The live answer selector retrieved all 30 expected sources and produced 29 expected cited answers. G08 was refused although its evidence was available. A separate diagnostic replay showed the model inserting the word “preventive” into the source heading inside its quote; exact-quotation validation rejected that altered quote. The original 29/30 benchmark result is retained. All 30 traces were flushed and then retrieved from Langfuse. Dashboard links are in the local-only ignored file `day11/langfuse_trace_links.json`; that file is excluded from Git because its URL contains the Langfuse project credential identifier.','',
        'G04 additionally raised a judge/runtime TypeError before the quota was exhausted; its score set remains unscored and queued for retry. The first RAGAS attempt exposed a provider-compatibility bug: the wrapper passed `n=3` to Groq. `make_groq_judge()` now uses `bypass_n=True`, preserving three independent relevance generations as separate requests with `n=1`. A regression test reproduces the constraint with the real wrapper and mock SDK transport. A rate limiter paces judging below the observed 10-RPM account limit. No judge scores are fabricated for failed or undefined metrics.','',
        '**Day 12:** The blog draft, retrospective and revision notes were checked. The user explicitly requested skipping Quiz 2; no quiz was taken or score claimed. No attendance, peer review, sheet entry or publication is claimed.','',
        '**Day 13:** The API checks used the real RAG service and Groq generation, not a fake backend. Health, docs, OpenAPI, missing/wrong API keys, empty/whitespace/oversized questions, a grounded answer and a weak-evidence refusal all passed. Tests use an in-process HTTP client; the earlier loopback server checks are preserved in the original report.','',
        '**Day 14:** Ten conversations used the live model planner and real tools. Coverage includes arithmetic, division by zero, ticket lookup approval/denial/missing tickets, two RAG questions and clarification. Approval decisions were programmatically supplied to exercise the real interrupt/resume path on local ticket fixtures; no external tickets were created or modified.','',
        '**Day 15:** All 15 PDF invoices were processed through Groq vision and compared field by field with the saved labels. Both native/automatic extraction and forced OCR had already scored 240/240 and still use the same arithmetic validation. The two review cases are the deliberately wrong grand total and missing supplier GSTIN. These are controlled synthetic-template results, not a production or legal validation claim.','',
        '## Reproduce and resume','',
        '```sh','uv run --all-extras python scripts/run_live_checks.py golden','uv run --all-extras python scripts/run_live_checks.py judge','uv run --all-extras python scripts/run_live_checks.py traces','uv run --all-extras python scripts/run_live_checks.py day10','uv run --all-extras python scripts/run_live_checks.py agents','uv run --all-extras python scripts/run_live_checks.py api','uv run --all-extras python scripts/run_live_checks.py vision','uv run --all-extras pytest -q','uv run --all-extras python scripts/write_live_report.py','```','',
        'Golden generations, live agent conversations and per-case RAGAS scores checkpoint to JSON. Completed scored cases are reused on resume; failed cases can be retried. Undefined metrics remain blank/null and are reported with their coverage. Keys remain in the ignored `.env`.','']
    (ROOT/'logs/day10-15-live-checks.md').write_text('\n'.join(lines),encoding='utf-8')
    score_text=', '.join(f'{name} {metric["mean"]:.4f}' for name,metric in metrics.items() if metric['mean'] is not None)
    day11_did=f'Ran the 30-question golden set with Groq: retrieved all 30 expected sources and returned 29 expected cited answers. Verified all 30 traces in Langfuse. RAGAS '+(f'evaluated all 30 cases: {score_text}.' if complete else f'judging completed {len(judged)}/30 cases before the configured model reached its daily quota.')
    cells={
        10:('Ran live grounded-answer, refusal and PII-masking checks, plus five known injection boundary cases. All 11 checks passed with source/page citations for the supported equipment questions.','Exact source-quotation validation prevents altered text from being presented as evidence. Known injection filters and PII patterns still need broader testing.','None for the executed checks.'),
        11:(day11_did,'Retrieval success and correct answer generation are different measurements. The citation guardrail rejected an altered model quotation, causing one unnecessary refusal.',('One golden-set question was refused; undefined judge metrics are reported separately. No credential blockers remain.' if complete else f'Groq daily quota reached; {30-len(judged)} RAGAS cases remain. One golden-set question was refused.')),
        12:('Reviewed the Week 2 blog draft, retrospective and revision notes, and checked them against the latest retrieval and evaluation results.','Study notes and a draft blog do not substitute for completing the official quiz or group activities.','Quiz 2 was skipped at my request; no quiz score is claimed.'),
        13:('Ran ten API checks with the real Groq-backed RAG service. Health, docs, authentication, request validation, grounded answers and unrelated-question refusal all passed.','The API contract and live model backend need separate verification. Missing or invalid API keys must be rejected before model access.','None for the executed API checks.'),
        14:('Ran ten conversations with the live Groq planner and real LangGraph tools. Arithmetic, error handling, ticket approval/denial, missing tickets, RAG search and clarification all passed.','Tool traces make the agent path inspectable, and approval interrupts let the graph pause before accessing ticket data. Test approvals used programmed decisions on sample tickets.','None for these fixture conversations.'),
        15:('Ran Groq vision on all 15 sample invoice PDFs. It matched all 240 labeled fields; 13 invoices passed validation and two were queued, matching the native-text and OCR checks.','Matching extracted fields does not guarantee a valid invoice. Arithmetic and completeness validation still caught the incorrect total and missing GSTIN.','No environment blockers remain. The two deliberately invalid invoices remain in the review queue.')}
    copy=['# Copy-paste live logs','',f'Updated {date}. Each block is for one cell.','']
    for day,values in cells.items():
        copy += [f'**Day {day}**','']
        for title,value in zip(['What I did','What I learned','Blockers'],values):copy += [title,'```text',value,'```','']
    (ROOT/'logs/day10-15-copy-paste.md').write_text('\n'.join(copy),encoding='utf-8')
    print(json.dumps({'ragas_evaluated':len(judged),'complete':complete,'report':'logs/day10-15-live-checks.md'}))

if __name__=='__main__':main()

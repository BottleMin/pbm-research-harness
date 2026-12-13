"""Read-only triage for English and Korean manuscript prose. No external dependencies."""
import argparse
import re
from pathlib import Path

RULES = {
    'priority': (r'\b(?:the first|first ever|first-ever|unprecedented|only existing)\b|최초|유일한', 'Review the closest prior work and limit priority to the verified scope.'),
    'scope': (r'\b(?:optimal(?:ly)?|universal(?:ly)?|arbitrary|always|guarantees?|best views?)\b|최적의|모든 조건', 'Specify objective, feasible space and evidence for the bound.'),
    'transfer': (r'\b(?:generaliz\w*|generalis\w*|robust\w*|model[- ]agnostic|unseen)\b|일반화|강건', 'Check held-out units, perturbation ranges or model families.'),
    'comparison': (r'\b(?:outperforms?|state[- ]of[- ]the[- ]art|sota|significan\w*|consistently)\b|유의미|일관되게', 'Check protocol, uncertainty, exceptions and statistical meaning.'),
    'mechanism': (r'\b(?:causes?|proves?|confirms?|validates?|due to|fails? to capture|captures?)\b|입증|때문에', 'Separate direct observations from causal or representation claims.'),
    'promotion': (r'\b(?:very effective|remarkable|impressive|outstanding|various scenarios|novel framework)\b|획기적|압도적', 'Name the concrete distinction, metric or setting.'),
    'pending': (r'\b(?:TODO|TBD|FIXME|CITATION NEEDED|PLACEHOLDER)\b|\\cite\w*\{\s*\}|\[(?:metric|value|dataset)\]', 'Resolve the placeholder before submission.'),
}
AD = {
    'acquisition': (r'\b(?:agentic|zero[- ]shot|joint(?:ly)?|real[- ]world|detects? (?:defects|anomalies)|physical acquisition)\b|결함을 탐지|공동 최적화', 'Check loop, training scope, executable actions, replay and selector/evaluator roles.'),
    'oracle': (r'\b(?:oracle|ground[- ]truth|defect labels?|downstream scores?)\b|정답 라벨', 'Identify when this information becomes available and who can access it.'),
}

def scan(path, ad=False):
    rules=dict(RULES)
    if ad:
        rules.update(AD)
    expressions=[(k,re.compile(p,re.I),msg) for k,(p,msg) in rules.items()]
    fence=None
    for num,line in enumerate(path.read_text(encoding='utf-8-sig').splitlines(),1):
        if path.suffix.lower()=='.tex':
            line=re.split(r'(?<!\\)%',line,1)[0]
            if re.search(r'\\begin\{(?:verbatim|lstlisting|minted)\}',line):
                fence='tex'
            if fence:
                if re.search(r'\\end\{(?:verbatim|lstlisting|minted)\}',line):
                    fence=None
                continue
        elif path.suffix.lower() in ('.md','.markdown'):
            marker=re.match(r'^\s*(`{3,}|~{3,})',line)
            if marker:
                token=marker.group(1)
                fence=None if fence and token.startswith(fence) else (fence or token)
                continue
            if fence:
                continue
        line=re.sub(r'\\(?:cite\w*|ref|label|url)\{[^{}]+\}', '',line)
        for key,pat,msg in expressions:
            for m in pat.finditer(line):
                yield f'{path}:{num} [{key}] {m.group()} — {msg}'

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('files',nargs='+',type=Path)
    parser.add_argument('--ad',action='store_true')
    args=parser.parse_args()
    hits=[h for f in args.files for h in scan(f,args.ad)]
    for hit in hits:
        print(hit)
    print(f'{len(hits)} review flags. Verify claims manually.')

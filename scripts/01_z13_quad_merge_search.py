#!/usr/bin/env python3
import argparse,csv,itertools,math,re
from collections import Counter,defaultdict
from pathlib import Path
REPO_ROOT=Path(__file__).resolve().parent.parent
DATA_DIR=REPO_ROOT/'data'
CIPHER=['A','E','N','⊕','⊗','K','⊗','M','⊗','⊥','N','A','M']
SYMBOLS=list(dict.fromkeys(CIPHER)); END='\0'
def clean(s): return ''.join(c for c in str(s).upper() if 'A'<=c<='Z')
def canonical(seq):
 d={}; out=[]
 for x in seq:
  if x not in d: d[x]=chr(65+len(d))
  out.append(d[x])
 return ''.join(out)
def read_counts(path, name_col):
 with open(path,encoding='utf-8-sig',newline='') as f: rows=list(csv.reader(f))
 header_i=next(i for i,r in enumerate(rows) if name_col in [x.strip().upper() for x in r])
 hdr=[x.strip().upper() for x in rows[header_i]]; ni=hdr.index(name_col); ci=hdr.index('FREQUENCY (COUNT)')
 out=Counter()
 for row in rows[header_i+1:]:
  if len(row)<=max(ni,ci): continue
  name=clean(row[ni]); raw=row[ci].replace(',','').strip()
  if not name or not raw: continue
  try: count=int(float(raw))
  except: continue
  if count>0: out[name]+=count
 return out
def make_trie(names):
 root={}
 for name,count in names.items():
  n=root
  for ch in name: n=n.setdefault(ch,{})
  n[END]=(name,count)
 return root
def prefix_mapping(prefix,target):
 mapping={}; used={}
 for cls,ch in zip(target,prefix):
  if cls in mapping:
   if mapping[cls]!=ch:return None
  else:
   if ch in used and used[ch]!=cls:return None
   mapping[cls]=ch;used[ch]=cls
 return mapping
def walk(node,target,pos,mapping,used,found):
 if pos==len(target):
  if END in node:found.append(node[END])
  return
 cls=target[pos]
 if cls in mapping:
  child=node.get(mapping[cls])
  if child is not None:walk(child,target,pos+1,mapping,used,found)
 else:
  for ch,child in node.items():
   if ch==END or ch in used:continue
   mapping[cls]=ch;used.add(ch);walk(child,target,pos+1,mapping,used,found);used.remove(ch);del mapping[cls]
def main():
 ap=argparse.ArgumentParser(description='Search Z13 four-symbol-merge hypotheses against Census name CSVs.')
 ap.add_argument('--first-names',default='Names2020_FirstNames_Sex(Sheet1).csv')
 ap.add_argument('--last-names',default='Names2020_LastNames_RaceHispanic(Sheet1).csv')
 ap.add_argument('--output-prefix',default=str(DATA_DIR/'01_z13_census_quad'))
 args=ap.parse_args()
 firsts=read_counts(args.first_names,'FIRST NAME')
 lasts=read_counts(args.last_names,'LAST NAME')
 bylen=defaultdict(dict)
 for n,c in lasts.items():
  if 1<=len(n)<=12:bylen[len(n)][n]=c
 tries={L:make_trie(g) for L,g in bylen.items()}
 rows=[]; summary=[]
 for quad in itertools.combinations(SYMBOLS,4):
  base=quad[0]; merged=set(quad)
  target=canonical([base if x in merged else x for x in CIPHER])
  hits={}
  for flen in range(1,13):
   trie=tries.get(13-flen)
   if trie is None:continue
   for first,fc in firsts.items():
    if len(first)!=flen:continue
    mapping=prefix_mapping(first,target[:flen])
    if mapping is None:continue
    found=[];walk(trie,target,flen,mapping.copy(),set(mapping.values()),found)
    for last,lc in found:hits[(first,last)]=(fc,lc)
  scored=sorted(((fc*lc,first,last,fc,lc) for (first,last),(fc,lc) in hits.items()),reverse=True)
  label='='.join(quad)
  summary.append({'hypothesis':label,'merged_symbols':label,'pattern':target,'match_count':len(scored)})
  for rank,(proxy,first,last,fc,lc) in enumerate(scored,1):
   rows.append({'hypothesis':label,'pattern':target,'rank_within_hypothesis':rank,'first_name':first,'surname':last,'first_count':fc,'surname_count':lc,'marginal_count_product_proxy':proxy})
  print(f'{label:15} matches={len(scored):4} top=' + (f'{scored[0][1]} {scored[0][2]} ({scored[0][0]:,})' if scored else 'NONE'))
 with open(f'{args.output_prefix}_hypothesis_summary.csv','w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(summary[0]));w.writeheader();w.writerows(summary)
 with open(f'{args.output_prefix}_name_matches.csv','w',newline='',encoding='utf-8-sig') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]) if rows else ['hypothesis']);w.writeheader();w.writerows(rows)
 unique={(r['first_name'],r['surname']) for r in rows}
 print(f'\nFirst names: {len(firsts):,}; surnames: {len(lasts):,}; hypotheses: {len(summary)}; total hits: {len(rows):,}; unique pairs: {len(unique):,}')
 print(f'Files: {args.output_prefix}_hypothesis_summary.csv, {args.output_prefix}_name_matches.csv')
if __name__=='__main__':main()

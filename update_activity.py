#!/usr/bin/env python3
"""Render verified public PR activity; --snapshot uses bundled data, no network.
Github Actions uses its automatic repository-scoped token, not a personal token.
"""
from pathlib import Path
from datetime import date, timedelta, datetime, timezone
from collections import Counter
from urllib.request import Request, urlopen
from urllib.parse import urlencode
from html import escape
import argparse, os, json, sys
ROOT=Path(__file__).resolve().parents[1]
ASSETS=ROOT/'assets'
USER='manavredhu'
BG='#0a0c10'; BORDER='#24272e'; FG='#e5e7eb'; MUTED='#969ca7'; RED='#ef5156'
def api(path,query,token):
    url='https://api.github.com'+path+'?'+urlencode(query)
    req=Request(url,headers={'Accept':'application/vnd.github+json','Authorization':'Bearer '+token,'User-Agent':'manavredhu-profile-activity','X-GitHub-Api-Version':'2022-11-28'})
    with urlopen(req,timeout=30) as response: return json.load(response)
def public_snapshot(token):
    # Search can be capped at 1000. Fail rather than silently undercount.
    records=[]
    for page in range(1,11):
        res=api('/search/issues',{'q':f'author:{USER} is:pr is:public','per_page':100,'page':page,'sort':'created','order':'desc'},token)
        if res.get('incomplete_results') or res.get('total_count',0)>1000: raise RuntimeError('Search incomplete or exceeds 1,000 results')
        records += [{'url':item['html_url'],'created_at':item['created_at'],'state':item['state'],'draft':item.get('draft',False)} for item in res['items']]
        if len(records)>=res['total_count']: break
    if len(records)!=res['total_count']: raise RuntimeError('Unexpected search result count')
    return {'as_of':datetime.now(timezone.utc).date().isoformat(),'prs':records}
def text(x,y,s,size=22,fill=FG,weight=400,anchor='start'):
    return f'<text x="{x}" y="{y}" font-family="DejaVu Sans Mono, monospace" font-size="{size}" fill="{fill}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(s))}</text>'
def rect(x,y,w,h,c,rx=1):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{c}" rx="{rx}"/>'
def wrap(h,b,label):return f'<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="{h}" viewBox="0 0 1200 {h}" role="img" aria-label="{escape(label,quote=True)}"><rect x=".5" y=".5" width="1199" height="{h-1}" rx="9" fill="{BG}" stroke="{BORDER}"/>{b}</svg>'
def heading(t,sub):return rect(25,24,10,10,RED,2)+text(47,37,t,23,FG,700)+text(1173,37,sub,18,MUTED,400,'end')
def render(data):
    now=date.fromisoformat(data['as_of'])
    rows=data['prs']
    byproject=Counter('/'.join(p['url'].split('/')[3:5]) for p in rows)
    open_count=sum(p['state']=='open' for p in rows)
    closed_count=sum(p['state']=='closed' for p in rows)
    active_count=sum(p['draft'] for p in rows if p['state']=='open')
    numbers=[(len(rows),'PRs opened'),(open_count,'Open'),(closed_count,'Closed'),(active_count,'Drafts')]
    stat=heading('stats',f'public PR search · {now:%d %b %Y}')
    for i,(n,l) in enumerate(numbers):
        x=47+i*162
        stat+=text(x,91,n,34,FG,700)
        # Equal scale for all bars. One cell per normalized step.
        maxn=max(1,len(rows))
        lit=round(n/maxn*10)
        for j in range(10):stat+=rect(x,206-j*10,105,8,'#cf4248' if j<lit else '#262027',1)
        stat+=text(x,247,l,18,MUTED)
    stat+='<path d="M690 70V259" stroke="#282c34"/>'
    stat+=text(718,88,'PRs by project',20,FG,700)
    ordered=byproject.most_common(4)
    # 36 proportionate squares, allocated by largest remainder to exactly 36
    total=sum(v for _,v in ordered)
    alloc=[int(v*36/total) for _,v in ordered] if total else []
    for idx in sorted(range(len(alloc)),key=lambda i:ordered[i][1]*36/total-alloc[i],reverse=True)[:36-sum(alloc)]:alloc[idx]+=1
    colors=['#e65357','#9b383e','#693039','#43232a']
    seq=[colors[i] for i,count in enumerate(alloc) for _ in range(count)]
    for j,c in enumerate(seq):stat+=rect(718+(j%18)*24,105+(j//18)*19,20,15,c,1)
    for index,((project,n),color) in enumerate(zip(ordered,colors)):
        y=165+27*index
        name=project.split('/')[-1]
        stat+=rect(719,y-13,11,11,color,2)+text(740,y,name,18,MUTED)+text(1153,y,n,18,FG,400,'end')
    (ASSETS/'stats.svg').write_text(wrap(280,stat,'Public PR search: '+', '.join(f'{n} {l}' for n,l in numbers)),encoding='utf-8')
    # 53 columns x 7 days. Only PR creation counts are represented, not commits.
    counts=Counter(date.fromisoformat(p['created_at'][:10]) for p in rows)
    start=now-timedelta(days=now.weekday()+52*7)
    day_colors=['#20242b','#613037','#9b343b','#cf4148','#f06065']
    cal=heading('activity','PRs opened · last 53 weeks')
    for w in range(53):
        d=start+timedelta(weeks=w)
        x=62+w*16
        if w==0 or d.month!=(d-timedelta(days=7)).month:
            cal+=text(x,74,d.strftime('%b'),14,MUTED)
        for weekday in range(7):
            dt=d+timedelta(days=weekday)
            if dt>now: continue
            n=counts[dt]
            cal+=rect(x,85+weekday*16,13,13,day_colors[min(n,4)],2)
    for dow,y in [('Mon',96),('Wed',128),('Fri',160)]:cal+=text(24,y,dow,13,MUTED)
    period=[v for d,v in counts.items() if start<=d<=now]
    cal+=text(952,105,sum(period),32,RED,700)+text(952,129,'PRs opened',18,MUTED)
    cal+=text(952,165,len(period),27,FG,700)+text(952,190,'active PR days',18,MUTED)
    cal+=text(24,232,'PR openings only · not total GitHub contributions',16,MUTED)
    cal+=text(1004,232,'less',15,MUTED)
    for i,c in enumerate(day_colors):cal+=rect(1050+i*15,218,12,12,c,1)
    cal+=text(1175,232,'more',15,MUTED,400,'end')
    (ASSETS/'activity.svg').write_text(wrap(255,cal,'PR opening activity by day for the last 53 weeks'),encoding='utf-8')
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--snapshot',action='store_true')
    args=parser.parse_args()
    if args.snapshot:
        data=json.loads((ROOT/'scripts/snapshot.json').read_text())
    else:
        token=os.environ.get('GITHUB_TOKEN')
        if not token: sys.exit('GITHUB_TOKEN missing; old charts left untouched.')
        data=public_snapshot(token)
    render(data)
    print('Rendered public PR stats and calendar from', len(data['prs']), 'records.')

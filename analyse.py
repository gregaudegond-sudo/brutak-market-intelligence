import json, urllib.request, statistics, time, pathlib, sys, math
URL='https://auctionhouse.tk.gg/api/m/eu-2-114'
ROOT=pathlib.Path(__file__).parent

def analyse(d, now=None, commission=.05):
 now=time.time() if now is None else now
 if not 0<=commission<1: raise ValueError("Commission invalide")
 h=d['house']; assert h['key']=='eu-2-114', 'Marché incorrect'
 age=now-h['snapshot']/1000
 if not -300<=age<=10800: raise ValueError('Relevé ancien ou horodatage invalide')
 assert len(d['items'])==h['items'], 'Relevé incomplet'
 out=[]
 for i in d['items']:
  o=dict(zip(d['f'],i['o'])); a=o.get('ask'); b=o.get('ask2'); v=o.get('vol24') or 0
  hist=[x for x in i.get('s',[]) if isinstance(x,(int,float)) and x>0]
  if (o.get('listed') or 0)<20 or (o.get('depth5') or 0)<10 or not a or not b or v<20 or len(hist)<12 or not o.get('value24') or not o.get('median'): continue
  target=math.floor(min(b,statistics.median(hist),o['value24']/v,o['median']))-1
  net=target*(1-commission)-a
  if net/a<.2: continue
  spread=(max(hist)-min(hist))/statistics.median(hist)
  score=round(40*min(net/a,1)+35*min(math.log10(v)/4,1)+25/(1+spread))
  out.append(dict(id=i['id'],name=i['name'],category=i['cls'],ask=a,target=target,margin=round(net/a*100,1),volume_estimated=v,score=score,listed=o.get('listed'),depth=o.get('depth5')))
 return dict(snapshot=h['snapshot'],items=h['items'],commission=commission,opportunities=sorted(out,key=lambda x:x['score'],reverse=True))
if __name__=='__main__':
 if len(sys.argv)>1: d=json.loads(pathlib.Path(sys.argv[1]).read_text())
 else:
  with urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'BrutakMarket/1.0'}),timeout=60) as r: d=json.load(r)
 result=analyse(d, commission=float(__import__('os').environ.get('AH_COMMISSION','0.05')))
 if len(sys.argv)==1 and time.time()-result['snapshot']/1000>10800: raise ValueError('Relevé trop ancien')
 p=ROOT/'docs'/'market.json'; p.write_text(json.dumps(result,ensure_ascii=False)); print(len(result['opportunities']))

import re,json,sys,urllib.request,urllib.parse
def search(q,sp):
    u="https://www.youtube.com/results?search_query="+urllib.parse.quote(q)+"&sp="+sp
    t=urllib.request.urlopen(urllib.request.Request(u,headers={"Accept-Language":"en"}),timeout=20).read().decode('utf-8','ignore')
    d=json.loads(re.search(r'var ytInitialData = (\{.*?\});</script>',t,re.S).group(1)); out=[]
    def walk(o):
        if isinstance(o,dict):
            if 'videoRenderer' in o:
                v=o['videoRenderer']; out.append((v.get('viewCountText',{}).get('simpleText',''), v.get('publishedTimeText',{}).get('simpleText',''), v.get('title',{}).get('runs',[{}])[0].get('text','')))
            for x in o.values(): walk(x)
        elif isinstance(o,list):
            for x in o: walk(x)
    walk(d); return out
for q in sys.argv[1:]:
    print('##',q)
    for v in search(q,"EgIIBA%253D%253D")[:7]: print('  ',v[0],'|',v[1],'|',v[2][:80])

import json,sys,time,urllib.request,urllib.parse
def api(params):
    params=dict(params,format='json',action='query')
    url='https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(params)
    for t in range(6):
        try:
            r=urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'E2A-video-research/1.0'}),timeout=60)
            return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code==429: time.sleep(35); continue
            raise
    raise SystemExit('rate limited')
def show(d):
    for p in d.get('query',{}).get('pages',{}).values():
        ii=(p.get('imageinfo') or [{}])[0]; m=ii.get('extmetadata',{})
        g=lambda k:(m.get(k,{}).get('value') or '')
        print(' ',p['title'],'|',g('LicenseShortName'),'|',ii.get('width'),'x',ii.get('height'),'|',g('Artist')[:60].replace('\n',' '),'|',g('DateTimeOriginal')[:25])
mode=sys.argv[1]
for q in sys.argv[2:]:
    print('##',q)
    base={'prop':'imageinfo','iiprop':'extmetadata|url|size','iiextmetadatafilter':'LicenseShortName|Artist|DateTimeOriginal|ImageDescription'}
    if mode=='cat': d=api(dict(base,generator='categorymembers',gcmtitle=q,gcmlimit=200))
    else: d=api(dict(base,generator='search',gsrsearch=q,gsrnamespace=6,gsrlimit=30))
    json.dump(d,open('/tmp/bdl/research/'+''.join(c if c.isalnum() else '_' for c in q)[:60]+'.json','w'))
    show(d); time.sleep(8)

import os, sys, json, subprocess, re, traceback, time, html
ROOT=os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
OUT=os.path.join(ROOT,'out'); os.makedirs(OUT,exist_ok=True)
CFG=json.load(open('episodes.json'))
STATE=json.load(open('state.json')) if os.path.exists('state.json') else {'posted':[]}
NOTIFY=os.environ.get('NOTIFY_EMAIL','').strip()
YT_HINT=os.environ.get('YT_ACCOUNT_ID','').strip()
GM_HINT=os.environ.get('GMAIL_ACCOUNT_ID','').strip()
PRIVACY=(os.environ.get('PRIVACY') or 'public').strip()

def save_state(): json.dump(STATE,open('state.json','w'),indent=2)
def pick():
    want=os.environ.get('EPISODE','').strip()
    if want: return want
    for e in CFG['order']:
        if e not in STATE['posted']: return e
    return None
def render(ep):
    env=dict(os.environ,EP=ep)
    script={'mc':'film_mc.py','mcf':'film_mcf.py','mcf2':'film_mcf2.py','mcf3':'film_mcf3.py','town':'film_town.py'}.get(CFG['episodes'][ep].get('engine'),'film5.py')
    subprocess.run([sys.executable,script,'prep'],check=True,env=env)
    subprocess.run([sys.executable,script,'part','0','100000'],check=True,env=env)
    out=os.path.join(OUT,ep+'.mp4')
    subprocess.run(['ffmpeg','-y','-v','error','-i',f'part_{ep}_0.mp4','-i',f'film_{ep}.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','160k','-shortest',out],check=True)
    return out
def client():
    from composio import Composio
    kw=dict(api_key=os.environ['COMPOSIO_API_KEY'])
    try:
        return Composio(dangerously_allow_auto_upload_download_files=True,file_upload_dirs=[OUT],toolkit_versions={'youtube':'latest','gmail':'latest'},**kw)
    except TypeError:
        return Composio(**kw)
def run(cl,slug,args,acct=None):
    kw=dict(arguments=args,dangerously_skip_version_check=True)
    if acct: kw['connected_account_id']=acct
    uid=os.environ.get('COMPOSIO_USER_ID','').strip()
    if uid: kw['user_id']=uid
    return cl.tools.execute(slug,**kw)
def resolve(cl,toolkit,hint):
    try:
        r=cl.connected_accounts.list(toolkit_slugs=[toolkit])
        items=getattr(r,'items',None)
        if items is None: items=r if isinstance(r,list) else []
        act=[i for i in items if str(getattr(i,'status','')).upper()=='ACTIVE'] or list(items)
        for i in act:
            if hint and hint in (getattr(i,'id',None),getattr(i,'word_id',None),getattr(i,'alias',None)): return i.id
        if act: return act[0].id
    except Exception as e:
        print('account lookup failed:',e)
    return hint or None
def find_id(o):
    if isinstance(o,dict):
        for k in ('videoId','video_id'):
            if isinstance(o.get(k),str): return o[k]
        v=o.get('id')
        if isinstance(v,str) and re.fullmatch(r'[\w-]{11}',v): return v
        for x in o.values():
            r=find_id(x)
            if r: return r
    elif isinstance(o,list):
        for x in o:
            r=find_id(x)
            if r: return r
    return None
def notify(cl,subject,body,attach=None):
    print('NOTIFY:',subject,'|',body[:400])
    if not NOTIFY or cl is None: return
    args=dict(recipient_email=NOTIFY,subject=subject,body=body)
    if attach and os.path.exists(attach) and os.path.getsize(attach)<18*1024*1024: args['attachment']=attach
    try: run(cl,'GMAIL_SEND_EMAIL',args,acct=resolve(cl,'gmail',GM_HINT))
    except Exception as e: print('email failed:',e)
CHANNEL_ID=os.environ.get('CHANNEL_ID','UCRS_looHU5J72lS1cRRoPFA')
def recent(cl,acct,n=10):
    try:
        res=run(cl,'YOUTUBE_LIST_CHANNEL_VIDEOS',{'channelId':CHANNEL_ID,'part':'snippet','maxResults':n,'order':'date'},acct=acct)
        items=((res.get('data') or {}).get('response_data') or {}).get('items',[])
        out=[]
        for v in items:
            i=v.get('id'); vid=i.get('videoId') if isinstance(i,dict) else i
            out.append((vid,html.unescape(v.get('snippet',{}).get('title',''))))
        return out
    except Exception as e:
        print('recent failed:',e); return []
def stats_text(cl,acct):
    try:
        rec=recent(cl,acct,10)
        if not rec: return ''
        res=run(cl,'YOUTUBE_VIDEO_DETAILS',{'id':','.join(v for v,_ in rec),'part':'statistics'},acct=acct)
        items=((res.get('data') or {}).get('response_data') or {}).get('items',[])
        st={i['id']:i.get('statistics',{}) for i in items}
        return '\n\nCHANNEL STATS\n'+'\n'.join(f"{t[:50]}: {st.get(v,{}).get('viewCount','?')} views, {st.get(v,{}).get('likeCount','?')} likes, {st.get(v,{}).get('commentCount','?')} comments" for v,t in rec)
    except Exception as e:
        print('stats failed:',e); return ''
def latest_id(cl,acct,title):
    for _ in range(3):
        time.sleep(15)
        for vid,t in recent(cl,acct,5):
            if t.strip()==title.strip(): return vid
    return None
def upload(cl,path,meta):
    if os.environ.get('GOOGLE_REFRESH_TOKEN'):
        try:
            import yt_direct
            return yt_direct.upload(path,meta,PRIVACY),{'successful':True,'direct':True}
        except Exception as e:
            print('direct upload failed, falling back to Composio:',e)
    acct=resolve(cl,'youtube',YT_HINT)
    base=dict(title=meta['title'][:100],description=meta['description'],tags=meta['tags'],categoryId='24',privacyStatus=PRIVACY)
    res=run(cl,'YOUTUBE_MULTIPART_UPLOAD_VIDEO',dict(base,videoFile=path),acct=acct)
    if not (isinstance(res,dict) and res.get('successful')):
        print('multipart failed, trying fallback:',str(res)[:300])
        res=run(cl,'YOUTUBE_UPLOAD_VIDEO',dict(base,videoFilePath=path),acct=acct)
    if not (isinstance(res,dict) and res.get('successful')):
        raise RuntimeError('YouTube upload failed: '+str(res)[:600])
    vid=latest_id(cl,acct,meta['title'])
    return (vid or find_id(res.get('data'))), res
def main():
    ep=pick()
    cl=None
    try: cl=client()
    except Exception as e: print('Composio client failed:',e)
    if not ep:
        notify(cl,'Weird Town Bob: queue is empty','Every episode in episodes.json has been posted. Add more episodes.'); return 0
    meta=CFG['episodes'][ep]
    if cl is not None:
        ya=resolve(cl,'youtube',YT_HINT)
        if any(t.strip()==meta['title'].strip() for _,t in recent(cl,ya,10)):
            STATE['posted'].append(ep); save_state()
            notify(cl,f'Weird Town Bob: {ep} was already on the channel','Skipped to avoid a duplicate.'+stats_text(cl,ya)); return 0
    try: path=render(ep)
    except Exception:
        notify(cl,f'Weird Town Bob: render failed ({ep})',traceback.format_exc()[-1500:]); return 1
    if cl is None: print('No Composio client; video is in out/ (see workflow artifact).'); return 1
    try:
        vid,res=upload(cl,path,meta)
    except Exception:
        notify(cl,f'Weird Town Bob: upload failed ({ep}) - video attached',
               'The video rendered but the YouTube upload failed, so it is attached to this email. Post it manually.\n\nTitle:\n'+meta['title']+'\n\nDescription:\n'+meta['description']+'\n\nError:\n'+traceback.format_exc()[-1200:],attach=path)
        return 1
    STATE['posted'].append(ep); save_state()
    link=f'https://youtube.com/shorts/{vid}' if vid else '(video id not found in response)'
    notify(cl,f'Weird Town Bob: {ep} is up ({PRIVACY})',f'Posted: {meta["title"]}\n{link}\n\nPin your comment: Drop your name 👇'+stats_text(cl,resolve(cl,'youtube',YT_HINT)))
    return 0
if __name__=='__main__': sys.exit(main())

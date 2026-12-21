import os, json, requests
def token():
    r=requests.post('https://oauth2.googleapis.com/token',data={'client_id':os.environ['GOOGLE_CLIENT_ID'],'client_secret':os.environ['GOOGLE_CLIENT_SECRET'],'refresh_token':os.environ['GOOGLE_REFRESH_TOKEN'],'grant_type':'refresh_token'},timeout=30)
    r.raise_for_status(); return r.json()['access_token']
def upload(path,meta,privacy='public'):
    H={'Authorization':'Bearer '+token()}
    body={'snippet':{'title':meta['title'][:100],'description':meta['description'],'tags':meta['tags'],'categoryId':'24'},'status':{'privacyStatus':privacy,'selfDeclaredMadeForKids':False}}
    size=os.path.getsize(path)
    h=dict(H); h.update({'Content-Type':'application/json; charset=UTF-8','X-Upload-Content-Length':str(size),'X-Upload-Content-Type':'video/mp4'})
    r=requests.post('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',headers=h,data=json.dumps(body),timeout=60)
    r.raise_for_status(); url=r.headers['Location']
    with open(path,'rb') as f: r2=requests.put(url,headers={'Content-Length':str(size),'Content-Type':'video/mp4'},data=f,timeout=900)
    r2.raise_for_status(); return r2.json()['id']

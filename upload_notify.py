import json, os, sys, traceback
from composio import Composio
meta = json.load(open('out/meta.json'))
cfg = json.load(open('config.json'))
privacy = os.environ.get('PRIVACY') or 'public'
c = Composio(api_key=os.environ['COMPOSIO_API_KEY'])
extra = {'user_id': os.environ['COMPOSIO_USER_ID']} if os.environ.get('COMPOSIO_USER_ID') else {}

def run(slug, args, acct):
    return c.tools.execute(slug, args, connected_account_id=acct, dangerously_skip_version_check=True, **extra)

def find_id(o):
    if isinstance(o, dict):
        if isinstance(o.get('id'), str) and len(o['id']) == 11:
            return o['id']
        for v in o.values():
            r = find_id(v)
            if r: return r
    if isinstance(o, list):
        for v in o:
            r = find_id(v)
            if r: return r
    return None

def mail(subject, body, attach=False):
    args = {'recipient_email': cfg['notify_email'], 'subject': subject, 'body': body}
    if attach:
        args['attachment'] = 'out/video.mp4'
    try:
        r = run('GMAIL_SEND_EMAIL', args, cfg['gmail_account'])
        print('mail result', str(r)[:300])
        return True
    except Exception:
        traceback.print_exc()
        if attach:
            return mail(subject, body + '\n\n(Video could not be attached; download it from the GitHub Actions run artifacts.)', False)
        return False

if meta.get('empty'):
    mail('Weird Town Bot: queue is empty', 'No new episodes are queued. Ask Claude to write and add the next episodes to episodes.json.')
    sys.exit(0)

status, vid = 'FAILED', None
try:
    r = run('YOUTUBE_MULTIPART_UPLOAD_VIDEO', {
        'title': meta['title'][:100], 'description': meta['description'], 'tags': meta.get('tags', []),
        'categoryId': cfg.get('category_id', '24'), 'privacyStatus': privacy, 'videoFile': 'out/video.mp4'},
        cfg['youtube_account'])
    print('upload result', str(r)[:800])
    ok = (r.get('successful', True) if isinstance(r, dict) else True)
    vid = find_id(r)
    status = 'UPLOADED' if ok and vid else 'FAILED'
    if not ok:
        status = 'FAILED: ' + str(r.get('error'))[:300]
except Exception as e:
    traceback.print_exc()
    status = 'FAILED: ' + str(e)[:300]

link = f'https://youtube.com/shorts/{vid}' if vid else ''
body = f"Episode: {meta['id']}\nUpload status: {status} (privacy: {privacy})\n{link}\n\nTITLE:\n{meta['title']}\n\nDESCRIPTION:\n{meta['description']}\n\nPINNED COMMENT (paste it yourself):\n{meta.get('pinned','')}\n"
if status != 'UPLOADED':
    body += '\nThe video is attached so you can upload it manually in the YouTube app.'
mail(f"Weird Town Bot: {meta['id']} {'posted' if status == 'UPLOADED' else 'needs manual upload'}", body, attach=(status != 'UPLOADED'))
sys.exit(0 if status == 'UPLOADED' else 1)

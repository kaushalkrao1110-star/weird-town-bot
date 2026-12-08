import json, os, subprocess, sys
eps = json.load(open('episodes.json'))
st = json.load(open('state.json'))
want = sys.argv[1] if len(sys.argv) > 1 and sys.argv[1] else None
ep = want or next((k for k in eps if k not in st['done']), None)
os.makedirs('out', exist_ok=True)
if not ep:
    json.dump({'empty': True}, open('out/meta.json', 'w'))
    print('queue empty')
    sys.exit(0)
env = dict(os.environ, EP=ep)
subprocess.check_call([sys.executable, 'film.py', 'prep'], env=env)
subprocess.check_call([sys.executable, 'film.py', 'part', '0', '99999'], env=env)
subprocess.check_call(['ffmpeg', '-y', '-v', 'error', '-i', f'part_{ep}_0.mp4', '-i', f'film_{ep}.wav',
                       '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', 'out/video.mp4'])
meta = dict(eps[ep]); meta['id'] = ep
json.dump(meta, open('out/meta.json', 'w'), ensure_ascii=False)
if ep not in st['done']:
    st['done'].append(ep)
    json.dump(st, open('state.json', 'w'), indent=1)
print('rendered', ep)

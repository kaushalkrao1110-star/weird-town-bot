import datetime
import pipeline as P
cl=P.client(); ya=P.resolve(cl,'youtube',P.YT_HINT)
txt=P.stats_text(cl,ya); now=datetime.datetime.utcnow().strftime('%Y-%m-%d %H:%M')
open('stats_log.txt','a').write('--- '+now+' UTC'+txt+'\n')
P.notify(cl,'Weird Town Bob: stats check','Stats at '+now+' UTC'+txt)

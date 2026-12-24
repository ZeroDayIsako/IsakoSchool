import json, secrets, os
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs

# كي تزيد لاب جديد، زيدو هنا برك
POINTS={0:50,1:100,2:150,3:200,4:250,5:250,6:300,7:300,8:300,9:350}
FILE='points.json'

def load():
    try:
        return set(json.load(open(FILE)))
    except:
        return set()

def save():
    json.dump(sorted(list(SOLVED)), open(FILE,'w'))

SOLVED=load()
TOKENS={i: secrets.token_hex(16) for i in POINTS}
print('TOKENS تولدو - سريين')
print('SOLVED محفوظة:', SOLVED)

class H(BaseHTTPRequestHandler):
    def _json(self, obj):
        b=json.dumps(obj).encode()
        self.send_response(200)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        u=urlparse(self.path)
        path=u.path
        if path.startswith('/api/token'):
            lab=int(parse_qs(u.query).get('lab',['0'])[0])
            ref=self.headers.get('Referer','')
            if f'lab{lab}.html' not in ref:
                self._json({'ok':False,'error':'افتح Lab قبل'}); return
            self._json({'token':TOKENS.get(lab,'')}); return
        if path=='/api/points':
            pts=sum(POINTS[x] for x in SOLVED if x in POINTS)
            self._json({'solved':sorted(list(SOLVED)),'points':pts,'total':len(POINTS)}); return
        if path=='/api/reset':
            SOLVED.clear(); save()
            self._json({'ok':True}); return
        if path=='/':
            path='/index.html'
        f='.'+path
        if os.path.exists(f) and os.path.isfile(f):
            data=open(f,'rb').read()
            self.send_response(200)
            self.send_header('Content-Length',str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        else:
            self.send_response(404); self.end_headers()
    def do_POST(self):
        u=urlparse(self.path)
        ln=int(self.headers.get('Content-Length',0))
        body=self.rfile.read(ln) if ln else b'{}'
        try: data=json.loads(body)
        except: data={}
        if u.path=='/api/reset':
            SOLVED.clear(); save()
            self._json({'ok':True}); return
        if u.path=='/api/solve':
            lab=int(data.get('lab',0))
            if data.get('token')==TOKENS.get(lab):
                SOLVED.add(lab); save()
                pts=sum(POINTS[x] for x in SOLVED if x in POINTS)
                self._json({'ok':True,'points':pts}); return
            else:
                self._json({'ok':False,'error':'token غالط'}); return
        self._json({'ok':False})
    def log_message(self,*a): pass

print('Server on 8000')
HTTPServer(('0.0.0.0',8000),H).serve_forever()

"""Optional local semantic ranking. Run from this project with python semantic.py."""
import json, webbrowser, hashlib
from pathlib import Path
from http.server import BaseHTTPRequestHandler, HTTPServer
from sentence_transformers import SentenceTransformer
import numpy as np
model = SentenceTransformer('BAAI/bge-m3', trust_remote_code=False)
url='http://127.0.0.1:8787'
cache={}
def ranks(q, texts):
    keys=[hashlib.sha256(t.encode()).digest() for t in texts]
    missing={k:t for k,t in zip(keys,texts) if k not in cache}
    if missing:
        vectors=model.encode(list(missing.values()),normalize_embeddings=True,batch_size=8)
        cache.update(zip(missing,vectors))
    query=model.encode(q,normalize_embeddings=True)
    values=[float(np.dot(cache[k],query)) for k in keys]
    if len(cache)>12000:cache.clear()
    return values
class Handler(BaseHTTPRequestHandler):
    def send(self, data, mime):
        self.send_response(200)
        self.send_header('Content-Type',mime)
        self.send_header('Content-Length',str(len(data)))
        self.end_headers()
        self.wfile.write(data)
    def do_GET(self):
        if self.path!='/' or self.headers.get('Host')!=url[7:]:return self.send_error(404)
        data=(Path(__file__).parent/'index.html').read_bytes()
        self.send(data.replace(b'const semantic = false',b'const semantic = true'),'text/html; charset=utf-8')
    def do_POST(self):
        if self.path!='/rank' or self.headers.get('Origin')!=url or self.headers.get('Host')!=url[7:]: return self.send_error(403)
        try:
            n=int(self.headers['Content-Length'])
            if not 0<n<25000000:return self.send_error(413)
            data=json.loads(self.rfile.read(n))
            self.send(json.dumps(ranks(data['q'],data['texts'])).encode(),'application/json')
        except Exception as e:
            print(e)
            self.send_error(400)
server=HTTPServer(('127.0.0.1',8787),Handler)
print(url)
webbrowser.open(url)
server.serve_forever()

import http.server,urllib.parse,re,os
class H(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        q=urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query); name=re.sub(r'[^A-Za-z0-9_]','',q.get('name',['x'])[0])[:40]
        n=int(self.headers.get('Content-Length','0')); body=self.rfile.read(n)
        open(os.path.join('inbox',name+'.txt'),'wb').write(body)
        self.send_response(204); self.send_header('Access-Control-Allow-Origin','*'); self.end_headers()
    def log_message(self,*a): pass
http.server.HTTPServer(('127.0.0.1',8766),H).serve_forever()

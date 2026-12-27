import http.server,os,re,sys
os.chdir(sys.argv[1])
class H(http.server.SimpleHTTPRequestHandler):      # with byte ranges, which video seeking needs
    def log_message(s,*a): pass
    def do_GET(s):
        f=s.translate_path(s.path); m=re.match(r'bytes=(\d+)-(\d*)',s.headers.get('Range',''))
        if not(m and os.path.isfile(f)): return super().do_GET()
        n=os.path.getsize(f); a=int(m[1]); b=min(int(m[2] or n-1),n-1); s.send_response(206)
        for k,v in(('Content-Type',s.guess_type(f)),('Content-Range',f'bytes {a}-{b}/{n}'),('Content-Length',b-a+1),('Accept-Ranges','bytes')): s.send_header(k,str(v))
        s.end_headers()
        try:
            with open(f,'rb') as q: q.seek(a); s.wfile.write(q.read(b-a+1))
        except OSError: pass
http.server.ThreadingHTTPServer(('127.0.0.1',8791),H).serve_forever()

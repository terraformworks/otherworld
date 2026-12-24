"""Loopback only. Handle single byte-range requests for chapter seeking."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from functools import partial
from pathlib import Path
import re,sys

class Preview(SimpleHTTPRequestHandler):
    def send_head(self):
        self.remaining=None
        path=Path(self.translate_path(self.path))
        if path.suffix not in ('.mp4','.wav') or not path.is_file():
            return super().send_head()
        size=path.stat().st_size
        requested=re.fullmatch(r'bytes=(\d*)-(\d*)',self.headers.get('Range',''))
        start,end=0,size-1
        if requested:
            a,b=requested.groups()
            if a:
                start=int(a)
                if b:end=min(end,int(b))
            elif b:
                start=max(0,size-int(b))
            if start>end:
                self.send_response(416)
                self.send_header('Content-Range',f'bytes */{size}')
                self.end_headers()
                return
        stream=path.open('rb')
        stream.seek(start)
        self.remaining=end-start+1
        self.send_response(206 if requested else 200)
        self.send_header('Accept-Ranges','bytes')
        if requested:self.send_header('Content-Range',f'bytes {start}-{end}/{size}')
        self.send_header('Content-Type',self.guess_type(str(path)))
        self.send_header('Content-Length',str(self.remaining))
        self.end_headers()
        return stream

    def copyfile(self,source,outputfile):
        if self.remaining is None:return super().copyfile(source,outputfile)
        while self.remaining:
            chunk=source.read(min(65536,self.remaining))
            if not chunk:break
            outputfile.write(chunk)
            self.remaining-=len(chunk)

if __name__=='__main__':
    directory=Path(__file__).resolve().parents[2]/'dist/design'
    if not (directory/'index.html').is_file():sys.exit('Run build.py first.')
    port=int(sys.argv[1]) if len(sys.argv)>1 else 64120
    server=ThreadingHTTPServer(('127.0.0.1',port),partial(Preview,directory=str(directory)))
    print(f'http://127.0.0.1:{port}/',flush=True)
    server.serve_forever()

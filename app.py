from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
import os, time, json
from threading import Lock
from html import escape
lock=Lock()
tasks=[]
requests=0
duration=0.0
class App(BaseHTTPRequestHandler):
 def do_GET(self):
  global requests,duration
  start=time.monotonic()
  if self.path=='/health':
   self.send(503 if os.getenv('BROKEN')=='1' else 200,'text/plain','unhealthy' if os.getenv('BROKEN')=='1' else 'OK')
  elif self.path=='/metrics':
   with lock: body=f'# TYPE devshield_requests_total counter\ndevshield_requests_total {requests}\n# TYPE devshield_request_duration_seconds summary\ndevshield_request_duration_seconds_sum {duration}\ndevshield_request_duration_seconds_count {requests}\n'
   self.send(200,'text/plain; version=0.0.4',body); return
  elif self.path=='/':
   with lock: items=''.join('<li>'+escape(t)+'</li>' for t in tasks)
   self.send(200,'text/html',f'''<!doctype html><html><meta charset="utf-8"><title>DevShield</title><style>body{{font:18px system-ui;background:#edf2f7;color:#172b4d;max-width:760px;margin:60px auto;padding:20px}}main{{background:white;padding:32px;border-radius:16px}}input,button{{padding:12px;font:inherit}}button{{background:#145b87;color:white;border:0}}li{{padding:8px}}</style><main><h1>DevShield | Student Tasks</h1><p>Secure delivery demonstration · Version {escape(os.getenv('APP_VERSION','local'))}</p><form method="post"><input name="task" maxlength="200" required placeholder="Enter a task"><button>Add task</button></form><ul>{items}</ul><p>Tasks are stored in memory for this demo.</p></main></html>''')
  else: self.send(404,'text/plain','Not found')
  with lock: requests+=1; duration+=time.monotonic()-start
 def do_POST(self):
  from urllib.parse import parse_qs
  try: n=int(self.headers.get('Content-Length','0'))
  except ValueError: n=0
  if self.path!='/' or not 0<n<=4096: self.send(400,'text/plain','Invalid request'); return
  task=parse_qs(self.rfile.read(n).decode('utf-8',errors='replace')).get('task',[''])[0].strip()[:200]
  if task:
   with lock:
    if len(tasks)<100: tasks.append(task)
  self.send_response(303); self.send_header('Location','/'); self.end_headers()
 def send(self,status,kind,body):
  data=body.encode(); self.send_response(status); self.send_header('Content-Type',kind); self.send_header('Content-Length',str(len(data))); self.send_header('X-Content-Type-Options','nosniff'); self.end_headers(); self.wfile.write(data)
if __name__=='__main__': ThreadingHTTPServer(('0.0.0.0',8000),App).serve_forever()

import json,time
from urllib.request import Request,urlopen
class Client:
    def __init__(self,port): self.base=f'http://127.0.0.1:{port}'
    def post(self,endpoint,data):
        t=time.perf_counter_ns()
        req=Request(self.base+endpoint,data=json.dumps(data).encode(),headers={'Content-Type':'application/json'})
        with urlopen(req,timeout=2) as response: result=json.load(response)
        result['rtt_ms']=round((time.perf_counter_ns()-t)/1e6,3); return result
    def hint(self,level,start,enabled=True): return self.post('/route',dict(level=level,start=start,enabled=enabled))
    def reset(self,capacity=4): return self.post('/reset',dict(capacity=capacity))

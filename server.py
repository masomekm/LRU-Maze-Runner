import json, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from lru_cache import ObservableLRU as LRUCache
from pathfinding import MAPS, astar, locate, walkable

class RouteService:
    def __init__(self, capacity=4):
        self.cache=LRUCache(maxsize=capacity); self.lock=threading.Lock(); self.reset(capacity)
    def reset(self, capacity):
        if not 1<=capacity<=64: raise ValueError('Capacity must be 1..64')
        self.cache=LRUCache(maxsize=capacity); self.evicted_count=0; self.timing={True:[0,0.0],False:[0,0.0]}; self.hits=self.misses=self.bypasses=self.computations=self.requests=0
    def route(self, level, start, enabled=True):
        if not 0<=level<len(MAPS) or not walkable(level,start): raise ValueError('Invalid location')
        goal=locate(level,'E'); key=(level,start,goal)
        with self.lock:
            self.requests+=1; self.cache.last_evicted=None; t=time.perf_counter_ns()
            if enabled and key in self.cache:
                path=self.cache[key]; self.hits+=1; status='HIT'
            else:
                if enabled: self.misses+=1; status='MISS'
                else: self.bypasses+=1; status='BYPASS'
                path=astar(level,start,goal); self.computations+=1
                if enabled: self.cache[key]=path
            us=(time.perf_counter_ns()-t)/1000
            self.timing[enabled][0]+=1; self.timing[enabled][1]+=us
            evicted=self.cache.last_evicted
            if evicted is not None: self.evicted_count+=1
            return dict(cache_keys=list(self.cache.order), evicted=evicted, evicted_count=self.evicted_count, mean_on_us=self.timing[True][1]/self.timing[True][0] if self.timing[True][0] else None, mean_off_us=self.timing[False][1]/self.timing[False][0] if self.timing[False][0] else None, on_count=self.timing[True][0], off_count=self.timing[False][0], path=path,status=status,server_us=round(us,2),hits=self.hits,misses=self.misses,bypasses=self.bypasses,requests=self.requests,computations=self.computations,entries=len(self.cache),capacity=self.cache.maxsize)

def make_server(port=0):
    service=RouteService()
    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            try:
                n=int(self.headers.get('Content-Length','0'))
                if not 0<n<=4096: raise ValueError('Invalid body size')
                d=json.loads(self.rfile.read(n))
                if self.path=='/route': result=service.route(int(d['level']),tuple(map(int,d['start'])),bool(d.get('enabled',True)))
                elif self.path=='/reset':
                    with service.lock: service.reset(int(d['capacity']))
                    result={'ok':True}
                else: raise ValueError('Unknown endpoint')
                code=200
            except (ValueError,TypeError,KeyError,IndexError) as e: result={'error':str(e)}; code=400
            b=json.dumps(result).encode(); self.send_response(code); self.send_header('Content-Type','application/json'); self.send_header('Content-Length',str(len(b))); self.end_headers(); self.wfile.write(b)
        def log_message(self,*args): pass
    return ThreadingHTTPServer(('127.0.0.1',port),Handler)

if __name__=='__main__':
    s=make_server(8765); print('Listening on http://127.0.0.1:8765'); s.serve_forever()

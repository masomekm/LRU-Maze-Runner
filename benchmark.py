"""Identical HTTP workload with cache on/off; no artificial delay."""
import threading,csv,statistics
from server import make_server
from client import Client
from pathfinding import locate,neighbors

def compare_workload(capacity=4):
    s=make_server(); t=threading.Thread(target=s.serve_forever,daemon=True); t.start(); c=Client(s.server_port)
    start=locate(0,'S'); other=neighbors(0,start)[0]; trace=[start,other,start,other,start]*20
    rows=[]
    try:
        for enabled in (True,False):
            c.reset(capacity); results=[c.hint(0,p,enabled) for p in trace]; last=results[-1]
            rows.append(dict(mode='LRU' if enabled else 'OFF',requests=last['requests'],hits=last['hits'],misses=last['misses'],bypasses=last['bypasses'],computations=last['computations'],mean_server_us=round(statistics.mean(r['server_us'] for r in results),2),mean_rtt_ms=round(statistics.mean(r['rtt_ms'] for r in results),3)))
        return rows
    finally:s.shutdown();s.server_close();t.join()
def run():
    rows=compare_workload()
    with open('benchmark_results.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]); w.writeheader(); w.writerows(rows)
    for row in rows: print(row)
if __name__=='__main__':run()

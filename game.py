"""Persian live dashboard for the original playable maze."""
import tkinter as tk
from tkinter import ttk
from pathfinding import MAPS,locate,walkable,coins

BG='#101827'; PANEL='#19283b'; TEXT='#e5f0ff'; MUTED='#a9b9cf'
class Game:
    def __init__(self,root,client):
        self.root=root; self.client=client; self.level=0; self.total=0; self.enabled=tk.BooleanVar(value=True); self.capacity=tk.StringVar(value='4'); self.status=tk.StringVar(); self.metrics=tk.StringVar(); self.heading=tk.StringVar(); self.finished=False
        root.title('LRU Maze Runner 2.0'); root.configure(bg=BG); root.minsize(820,570)
        self.label(root,'LRU MAZE RUNNER  /  هزارتوی هوشمند',20, '#69e6d0').pack(pady=(8,0))
        tk.Label(root,textvariable=self.heading,font=('Tahoma',11),bg=BG,fg=TEXT).pack(pady=3)
        body=tk.Frame(root,bg=BG); body.pack(fill='both',expand=True,padx=12,pady=4)
        left=tk.Frame(body,bg=BG); left.pack(side='left',fill='both',expand=True)
        self.canvas=tk.Canvas(left,width=525,height=385,bg='#172538',highlightthickness=0); self.canvas.pack(fill='both',expand=True)
        self.canvas.bind('<Configure>',lambda e:self.draw() if hasattr(self,'pos') else None)
        bar=tk.Frame(left,bg=BG); bar.pack(fill='x',pady=6)
        ttk.Button(bar,text='راهنما [H]',command=self.hint).pack(side='left'); ttk.Checkbutton(bar,text='فعال‌سازی LRU',variable=self.enabled,command=self.toggle).pack(side='left',padx=4)
        ttk.Button(bar,text='شروع مجدد',command=self.restart).pack(side='right')
        self.status_label=tk.Label(left,textvariable=self.status,bg=PANEL,fg=TEXT,font=('Tahoma',11,'bold'),wraplength=500,pady=6); self.status_label.pack(fill='x')
        self.label(left,'حرکت: جهت‌ها یا WASD   |   راهنما: H',10,MUTED).pack(pady=4)
        side=tk.Frame(body,bg=PANEL,width=320); side.pack(side='right',fill='y',padx=(10,0)); side.pack_propagate(False)
        self.label(side,'پنل زنده حافظه کش',15,'#69e6d0',PANEL).pack(pady=(8,4))
        controls=tk.Frame(side,bg=PANEL); controls.pack(fill='x',padx=8)
        self.label(controls,'ظرفیت',10,TEXT,PANEL).pack(side='right')
        box=ttk.Combobox(controls,textvariable=self.capacity,values=['1','2','3','4','5','6','8'],width=4,state='readonly'); box.pack(side='right',padx=5); box.bind('<<ComboboxSelected>>',lambda e:self.reset_cache())
        ttk.Button(controls,text='پاک‌کردن کش',command=self.reset_cache).pack(side='left')
        self.label(side,'ترتیب خانه‌ها: چپ به راست، سپس ردیف بعد',9,MUTED,PANEL).pack(pady=(8,2))
        self.slots=tk.Frame(side,bg=PANEL); self.slots.pack(fill='x',padx=8)
        self.eviction=tk.StringVar(); tk.Label(side,textvariable=self.eviction,bg=PANEL,fg='#ffbc78',font=('Tahoma',10),wraplength=300,justify='center').pack(pady=5)
        self.metrics_label=tk.Label(side,textvariable=self.metrics,bg=PANEL,fg=TEXT,font=('Tahoma',10),justify='right',anchor='e'); self.metrics_label.pack(fill='x',padx=10)
        self.label(side,'مقایسه میانگین زمان پردازش',11,'#69e6d0',PANEL).pack(pady=(7,2))
        self.timing=tk.StringVar(); tk.Label(side,textvariable=self.timing,bg=PANEL,fg=TEXT,font=('Tahoma',10),justify='right',anchor='e',wraplength=300).pack(fill='x',padx=10)
        self.label(side,'مقایسه منصفانه: ۱۰۰ درخواست یکسان در هر حالت',9,MUTED,PANEL).pack(pady=(5,2))
        ttk.Button(side,text='اجرای آزمایش مقایسه‌ای',command=self.compare).pack(pady=2)
        self.comparison=tk.StringVar(value=''); tk.Label(side,textvariable=self.comparison,bg=PANEL,fg=TEXT,font=('Tahoma',9),justify='right',wraplength=300).pack(padx=8,pady=2)
        for k,dx,dy in [('Up',0,-1),('Down',0,1),('Left',-1,0),('Right',1,0),('w',0,-1),('s',0,1),('a',-1,0),('d',1,0)]: root.bind('<'+k+'>',lambda e,x=dx,y=dy:self.move(x,y))
        root.bind('<h>',lambda e:self.hint()); self.restart()
    def label(self,parent,text,size=10,fg=TEXT,bg=BG): return tk.Label(parent,text=text,font=('Tahoma',size),bg=bg,fg=fg)
    @staticmethod
    def key_text(key):
        level,start,goal=key; return f'L{level+1}: ({start[0]}, {start[1]}) → ({goal[0]}, {goal[1]})'
    def toggle(self):
        self.status.set('کش فعال است' if self.enabled.get() else 'کش غیرفعال است؛ مسیر دوباره محاسبه می‌شود'); self.status_label.config(fg=TEXT if self.enabled.get() else '#ffbc78'); self.root.focus_set()
    def update_panel(self,r):
        for w in self.slots.winfo_children(): w.destroy()
        keys=r.get('cache_keys',[]); capacity=r['capacity']
        for i in range(capacity):
            val=str(i+1)+'. '+self.key_text(keys[i]) if i<len(keys) else 'خالی'
            tk.Label(self.slots,text=val,bg='#294c59' if i<len(keys) else '#243347',fg=TEXT if i<len(keys) else MUTED,font=('Arial',9),pady=4).grid(row=i//2,column=i%2,sticky='ew',padx=2,pady=2)
        for i in range(2): self.slots.columnconfigure(i,weight=1)
        ev=r.get('evicted'); count=r.get('evicted_count',0)
        if ev: self.last_evicted=self.key_text(ev)
        self.eviction.set(f'آخرین حذف: {self.last_evicted}\nتعداد حذف‌ها: {count}')
        h,m,b,n,c=(r[k] for k in ('hits','misses','bypasses','requests','computations'))
        rate=100*h/(h+m) if h+m else 0; saved=100*h/n if n else 0
        self.metrics.set(f'درخواست‌ها: {n}     |     محاسبات A*: {c}\nHIT: {h}     |     MISS: {m}     |     BYPASS: {b}\nاشغال کش: {len(keys)}/{capacity}     |     نرخ HIT: {rate:.1f}%\nمحاسبات حذف‌شده: {h} از {n} ({saved:.1f}%)')
        def fmt(v): return '—' if v is None else f'{v:.2f} µs'
        self.timing.set(f"کش فعال ({r.get('on_count',0)}): {fmt(r.get('mean_on_us'))}\nکش غیرفعال ({r.get('off_count',0)}): {fmt(r.get('mean_off_us'))}\nمیانگین زنده؛ درخواست‌ها ممکن است متفاوت باشند.")
    def reset_cache(self):
        try:
            capacity=int(self.capacity.get()); self.comparison.set(''); self.client.reset(capacity); self.last_evicted='—'; self.update_panel(dict(capacity=capacity,hits=0,misses=0,bypasses=0,requests=0,computations=0)); self.status.set('کش پاک شد؛ دو بار H بزنید.'); self.status_label.config(fg=TEXT); self.path=[]; self.draw()
        except Exception as e: self.status.set(str(e))
        self.root.focus_set()
    def compare(self):
        from benchmark import compare_workload
        try:
            rows=compare_workload(int(self.capacity.get())); a,b=rows
            self.comparison.set(f"فعال: {a['computations']} محاسبه | {a['mean_server_us']:.2f} µs\nغیرفعال: {b['computations']} محاسبه | {b['mean_server_us']:.2f} µs\nکاهش محاسبات: {100*(1-a['computations']/b['computations']):.0f}%\nRTT فعال / غیرفعال (ms): {a['mean_rtt_ms']} / {b['mean_rtt_ms']}")
        except Exception as e: self.comparison.set(str(e))
        self.root.focus_set()
    def restart(self):
        self.level=0; self.total=0; self.finished=False; self.comparison.set(''); self.load(); self.reset_cache()
    def load(self):
        self.pos=locate(self.level,'S'); self.remaining=coins(self.level); self.path=[]; self.draw()
    def move(self,dx,dy):
        if self.finished:return
        q=(self.pos[0]+dx,self.pos[1]+dy)
        if not walkable(self.level,q):return
        self.pos=q; self.path=[]
        if q in self.remaining: self.remaining.remove(q); self.total+=10
        if q==locate(self.level,'E'):
            self.total+=50
            if self.level+1<len(MAPS): self.level+=1; self.load(); self.status.set('مرحله کامل شد!'); return
            self.finished=True; self.status.set(f'برنده شدید! امتیاز: {self.total}')
        self.draw()
    def hint(self):
        if self.finished:return
        try:
            r=self.client.hint(self.level,self.pos,self.enabled.get()); self.path=[tuple(p) for p in r['path']]
            status=r['status']; desc={'HIT':'بازیابی از کش','MISS':'محاسبه مسیر جدید','BYPASS':'محاسبه بدون کش'}[status]
            self.status.set(f"{status} | {desc}\nServer: {r['server_us']} µs  |  HTTP RTT: {r['rtt_ms']} ms"); self.status_label.config(fg={'HIT':'#69e6a3','MISS':'#ff8585','BYPASS':'#ffbc78'}[status]); self.update_panel(r); self.draw()
        except Exception as e:self.status.set(str(e))
        self.root.focus_set()
    def draw(self):
        self.heading.set(f'مرحله {self.level+1} از {len(MAPS)}     |     امتیاز {self.total}     |     سکه‌های باقی‌مانده {len(self.remaining)}')
        c=self.canvas; c.delete('all'); grid=MAPS[self.level]; w=max(c.winfo_width(),int(c['width'])); h=max(c.winfo_height(),int(c['height'])); size=min(w/len(grid[0]),h/len(grid)); ox=(w-size*len(grid[0]))/2; oy=(h-size*len(grid))/2
        for y,row in enumerate(grid):
            for x,ch in enumerate(row):
                a,b=ox+x*size,oy+y*size
                c.create_rectangle(a,b,a+size,b+size,fill='#314c65' if ch=='#' else '#172538',outline='#23394e')
                if ch=='E':c.create_rectangle(a+size*.12,b+size*.12,a+size*.88,b+size*.88,fill='#30bd80',outline=''); c.create_text(a+size/2,b+size/2,text='EXIT',fill='white',font=('Arial',8,'bold'))
        def dot(x,y,r,fill,outline='',width=1):
            a,b=ox+(x+.5)*size,oy+(y+.5)*size; c.create_oval(a-r*size,b-r*size,a+r*size,b+r*size,fill=fill,outline=outline,width=width)
        for x,y in self.path:dot(x,y,.10,'#51bfe9')
        for x,y in self.remaining:dot(x,y,.20,'#ffd365','#e3a733',2)
        dot(*self.pos,.35,'#69e6d0','white',2)

"""Fixed, immutable grid and A* shortest paths."""
import heapq
from collections import deque
MAPS = (
    ('###############','#S....#.......#','#.###.#.#####.#','#...#...#...#.#','###.#####.#.#.#','#...#.....#...#','#.###.#######.#','#.....#.......#','#.#####.#####.#','#.......#...E.#','###############'),
    ('###############','#S..#.........#','#.#.#.#######.#','#.#...#.....#.#','#.#####.###.#.#','#.......#...#.#','#######.#.###.#','#.....#.#.....#','#.###.#.#####.#','#...#.......E.#','###############'),
    ('###############','#S............#','#.###########.#','#.#.........#.#','#.#.#######.#.#','#.#.#.....#.#.#','#.#.#.###.#.#.#','#.#...#E#...#.#','#.#####.#####.#','#.............#','###############'),
)
def locate(level, symbol):
    return next((x,y) for y,row in enumerate(MAPS[level]) for x,c in enumerate(row) if c==symbol)
def walkable(level, p):
    x,y=p; grid=MAPS[level]
    return 0<=y<len(grid) and 0<=x<len(grid[y]) and grid[y][x]!='#'
def neighbors(level,p):
    x,y=p
    return [q for q in ((x+1,y),(x-1,y),(x,y+1),(x,y-1)) if walkable(level,q)]
def astar(level,start,goal):
    h=lambda p: abs(p[0]-goal[0])+abs(p[1]-goal[1])
    queue=[(h(start),0,start)]; cost={start:0}; parent={start:None}
    while queue:
        _,g,p=heapq.heappop(queue)
        if g!=cost[p]: continue
        if p==goal:
            path=[]
            while p is not None: path.append(p); p=parent[p]
            return path[::-1]
        for q in neighbors(level,p):
            if g+1<cost.get(q,float('inf')):
                cost[q]=g+1; parent[q]=p; heapq.heappush(queue,(g+1+h(q),g+1,q))
    return []
def coins(level):
    cells=[(x,y) for y,row in enumerate(MAPS[level]) for x,c in enumerate(row) if c=='.']
    return set(cells[4::max(1,len(cells)//6)][:6])

# Test report
- Python 3.13 Linux build environment: three unittest tests passed (LRU eviction, A* shortest paths for three maps against BFS, real HTTP hit/miss/eviction/bypass).
- Tkinter GUI smoke test under Xvfb: opened window, requested hint twice, observed HIT, closed cleanly.
- Benchmark: 100 requests each, cache on 98 hits/2 misses/2 computations; cache off 100 bypasses/100 computations. See CSV for measured timing.
- Windows/VS Code execution and manual play-through on user machine not verified.

## Version 2
- Four automated tests passed, including actual eviction identity, displayed recency order, bypass preservation and reset behavior.
- Tkinter/Xvfb smoke test passed: MISS/HIT, BYPASS, eight visible slots, and isolated comparison (98% fewer computations at capacity 4).
- The CSV was regenerated for this version; results vary by machine. Existing PDF/PPTX are the original documentation, not updated dashboard screenshots or timing measurements.
- Windows rendering and execution have not been independently tested.

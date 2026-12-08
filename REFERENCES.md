# Sources and provenance
- Thomas Kemmer, cachetools, https://github.com/tkem/cachetools — MIT license. The bundled Python source is from the locally installed distribution 7.1.4; the original license is included in vendor/cachetools/LICENSE. Direct git clone was attempted but DNS/network access in the build environment failed. The exact upstream commit was not verified. The implementation is used directly via LRUCache, not a reimplementation.
- https://github.com/tkem/cachetools/blob/master/docs/index.rst — upstream documentation.
- https://docs.python.org/3/library/http.server.html — HTTP server API.
- https://docs.python.org/3/library/tkinter.html — GUI API.
- Hart, Nilsson, Raphael (1968), A Formal Basis for the Heuristic Determination of Minimum Cost Paths, DOI: 10.1109/TSSC.1968.300136.
- Game, maps, HTTP wrapper, A* implementation, tests, and documentation are newly authored for this project, not copied from a GitHub game repository. If the instructor requires an existing game repository to be forked, this version does not fulfill that additional condition.

Version 2 adds an original instrumentation subclass to track recency and actual evictions from the bundled upstream LRUCache; the upstream source is unchanged. The Persian UI and benchmark dashboard are original additions.

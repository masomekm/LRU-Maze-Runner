"""Instrument the bundled upstream LRU without changing its eviction policy."""
from collections import OrderedDict
from vendor.cachetools import LRUCache

class ObservableLRU(LRUCache):
    def __init__(self, maxsize):
        super().__init__(maxsize)
        self.order = OrderedDict()
        self.last_evicted = None
    def __getitem__(self, key):
        value = super().__getitem__(key)
        if key in self:
            self.order[key] = None
            self.order.move_to_end(key)
        return value
    def __setitem__(self, key, value):
        super().__setitem__(key, value)
        self.order[key] = None
        self.order.move_to_end(key)
    def __delitem__(self, key):
        super().__delitem__(key)
        self.order.pop(key, None)
    def popitem(self):
        key, value = super().popitem()
        self.last_evicted = key
        return key, value
    def clear(self):
        super().clear()
        self.order.clear()
        self.last_evicted = None

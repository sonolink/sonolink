"""Apache License 2.0

Copyright (c) 2026-present SonoLink Development Team.

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.
"""

from __future__ import annotations

from collections import OrderedDict
from typing import Any, Final, override

import msgspec

from sonolink.models.settings import CacheSettings

UNSET: Final = msgspec.UNSET


class SLRUCache[K, V]:
    """Segmented LRU cache.

    New entries start in probation and move to protected when read again.
    Evictions come from probation.
    """

    __slots__ = ("_probation", "_protected", "_settings")

    def __init__(self, settings: CacheSettings | None = None) -> None:
        self._settings = settings or CacheSettings.default()
        self._probation: OrderedDict[K, V] = OrderedDict()
        self._protected: OrderedDict[K, V] = OrderedDict()

    @override
    def __repr__(self) -> str:
        return f"<SLRUCache entries={len(self)} max_items={self._settings.max_items}>"

    def __len__(self) -> int:
        return len(self._probation) + len(self._protected)

    def get(self, key: K, default: Any = UNSET) -> V | Any:
        if not self._settings.enabled:
            return default

        if key in self._protected:
            self._protected.move_to_end(key)
            return self._protected[key]

        if key not in self._probation:
            return default

        value = self._protected[key] = self._probation.pop(key)

        # protected holds at most 80%; on overflow, its oldest entry goes back to probation.
        if len(self._protected) > self._settings.max_items * 4 // 5:
            old_key, old_value = self._protected.popitem(last=False)
            self._probation[old_key] = old_value

        return value

    def put(self, key: K, value: V) -> None:
        if not self._settings.enabled or self._settings.max_items <= 0:
            return

        if key in self._protected:
            self._protected[key] = value
            self._protected.move_to_end(key)
            return

        self._probation[key] = value
        self._probation.move_to_end(key)

        if len(self) > self._settings.max_items:
            self._probation.popitem(last=False)

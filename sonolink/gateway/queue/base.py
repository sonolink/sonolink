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

from collections import Counter, deque
from collections.abc import Callable, Iterable, Iterator
from typing import TYPE_CHECKING, Any, cast, overload, override

from sonolink.models.track import Playable

if TYPE_CHECKING:
    from sonolink.models.playlist import Playlist


class ReadableCollection:
    """A base class for read-only collection operations."""

    __slots__ = ("_items",)

    def __init__(self) -> None:
        self._items: deque[Playable] = deque()

    @override
    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} size={len(self._items)}>"

    def __len__(self) -> int:
        return len(self._items)

    def __bool__(self) -> bool:
        return len(self._items) > 0

    def __iter__(self) -> Iterator[Playable]:
        return iter(self._items)

    def __contains__(self, item: object) -> bool:
        return item in self._items

    @overload
    def __getitem__(self, index: int) -> Playable: ...

    @overload
    def __getitem__(self, index: slice) -> list[Playable]: ...

    def __getitem__(self, index: int | slice) -> Playable | list[Playable]:
        if isinstance(index, int):
            return self._items[index]
        return list(self._items)[index]

    @property
    def count(self) -> int:
        """The number of tracks in this collection.

        Returns
        -------
        :class:`int`
            The total number of tracks currently held.
        """
        return len(self._items)

    def _as_playable(self, value: object) -> Playable:
        if not isinstance(value, Playable):
            raise TypeError(f"Expected Playable, got {type(value).__name__}")
        return value


class MutableQueueBase(ReadableCollection):
    """A base class for collections that can be modified."""

    __slots__ = ()

    @overload
    def __setitem__(self, index: int, value: Playable) -> None: ...

    @overload
    def __setitem__(self, index: slice, value: Iterable[Playable]) -> None: ...

    def __setitem__(
        self,
        index: int | slice,
        value: Playable | Iterable[Playable],
    ) -> None:
        """Replace the track(s) at ``index`` with ``value``.

        Mirrors ``list`` assignment semantics for both single indices and
        slices. All values are validated before any change is applied, so a
        failed assignment leaves the queue untouched.

        .. versionadded:: 1.4.0

        Parameters
        ----------
        index: :class:`int` | :class:`slice`
            The position(s) to replace.
        value: :class:`sonolink.models.Playable` | Iterable[:class:`sonolink.models.Playable`]
            The track(s) to store at ``index``. A single track is expected for
            an integer index; an iterable of tracks is expected for a slice.

        Raises
        ------
        :exc:`TypeError`
            When ``value`` is not an (iterable of) :class:`~sonolink.models.Playable`.
        :exc:`IndexError`
            When an integer ``index`` is out of range.
        """
        items = list(self._items)
        if isinstance(index, slice):
            items[index] = [
                self._as_playable(item) for item in cast("Iterable[object]", value)
            ]
        else:
            items[index] = self._as_playable(value)

        self._items = deque(items)

    def put(
        self,
        tracks: Iterable[Playable] | Playable | Playlist,
        /,
        *,
        atomic: bool = True,
    ) -> int:
        """Put one or more tracks at the end of the queue.

        Parameters
        ----------
        tracks: :class:`sonolink.models.Playable` | :class:`sonolink.models.Playlist` | Iterable[:class:`sonolink.models.Playable`]
            The track(s) or playlist to add to the queue.
        atomic: :class:`bool`
            Whether to insert the items atomically. If ``True``, all items must be
            Playable or a TypeError is raised and nothing is added. If ``False``,
            non-Playable items are filtered out. Defaults to ``True``.

        Returns
        -------
        :class:`int`
            The number of tracks added to the queue.

        Raises
        ------
        :exc:`TypeError`
            When ``atomic=True`` and a non-Playable item is encountered.
        """
        tracks = self._materialize_tracks(tracks, atomic=atomic)
        count = len(tracks)
        if count != 0:
            self._items.extend(tracks)
        return count

    def put_at(
        self,
        index: int,
        tracks: Iterable[Playable] | Playable | Playlist,
        /,
        *,
        atomic: bool = True,
    ) -> int:
        """Put one or more tracks at ``index``.

        Parameters
        ----------
        index: :class:`int`
            The index to insert the track(s) to.
        tracks: :class:`sonolink.models.Playable` | :class:`sonolink.models.Playlist` | Iterable[:class:`sonolink.models.Playable`]
            The track(s) or playlist to add to the queue.
        atomic: :class:`bool`
            Whether to insert the items atomically. If ``True``, all items must be
            Playable or a TypeError is raised and nothing is added. If ``False``,
            non-Playable items are filtered out. Defaults to ``True``.

        Returns
        -------
        :class:`int`
            The number of tracks added to the queue.

        Raises
        ------
        :exc:`TypeError`
            When ``atomic=True`` and a non-Playable item is encountered.
        """
        tracks = self._materialize_tracks(tracks, atomic=atomic)
        count = len(tracks)

        if count == 0:
            return 0

        items_length = len(self._items)

        if index < 0:
            index += items_length

        index = max(0, min(index, items_length))

        if count == 1:
            self._items.insert(index, tracks[0])
            return 1

        tail = items_length - index

        if index <= tail:  # insertion point is closer to (or equidistant from) the left
            self._items.rotate(-index)
            self._items.extendleft(reversed(tracks))
            self._items.rotate(index)
        else:
            self._items.rotate(tail)
            self._items.extend(tracks)
            self._items.rotate(-tail)

        return count

    @overload
    def remove(
        self,
        tracks: Iterable[Playable] | Playable | Playlist,
        /,
        *,
        remove_all: bool = ...,
        key: None = ...,
    ) -> int: ...

    @overload
    def remove(
        self,
        tracks: object,
        /,
        *,
        remove_all: bool = ...,
        key: Callable[[Playable], Any],
    ) -> int: ...

    def remove(
        self,
        tracks: Any,
        /,
        *,
        remove_all: bool = True,
        key: Callable[[Playable], Any] | None = None,
    ) -> int:
        """Remove one or more tracks from this queue.

        Parameters
        ----------
        tracks: :class:`sonolink.models.Playable` | :class:`sonolink.models.Playlist` | Iterable[:class:`sonolink.models.Playable`]
            The track(s) or playlist to remove from the queue.
        remove_all: :class:`bool`
            Whether to remove all occurrences of a track from this queue. When set to ``False``, only the first occurrence of each
            track is removed. Defaults to ``True``.
        key: Callable[[:class:`Playable`], Any] | None
            If provided, tracks are matched by comparing ``key(track)`` against
            each value in ``tracks`` instead of using equality directly. This lets
            you remove tracks without holding the original :class:`Playable`
            instance, e.g. ``queue.remove([track.identifier], key=lambda t: t.identifier)``.
            When ``key`` is set, items in ``tracks`` are used as-is and are not
            coerced to :class:`Playable`. A single string or bytes value is treated
            as one value, not as an iterable of characters. Defaults to ``None``.

            .. versionadded:: 1.3.0

        Returns
        -------
        :class:`int`
            The number of tracks removed from the queue.
        """
        to_remove = (
            self._materialize_tracks(tracks, atomic=False)
            if key is None
            else (
                list(tracks)
                if isinstance(tracks, Iterable)
                and not isinstance(tracks, (Playable, str, bytes))
                else [tracks]
            )
        )
        if not to_remove:
            return 0

        before = len(self._items)

        if key is None and remove_all:
            unwanted = set(to_remove)
            self._items = deque(t for t in self._items if t not in unwanted)

        elif key is None:
            counts = Counter(to_remove)
            items: deque[Playable] = deque()
            for track in self._items:
                if counts.get(track, 0) != 0:
                    counts.update({track: -1})
                else:
                    items.append(track)
            self._items = items

        elif remove_all:
            self._items = deque(t for t in self._items if key(t) not in to_remove)

        else:
            remaining = list(to_remove)
            items = deque()
            for track in self._items:
                track_key = key(track)
                if track_key in remaining:
                    remaining.remove(track_key)
                else:
                    items.append(track)
            self._items = items

        return before - len(self._items)

    def clear(self) -> None:
        """Remove all items from the queue."""
        self._items.clear()

    def _materialize_tracks(
        self,
        tracks: Iterable[object] | Playable | Playlist,
        *,
        atomic: bool,
    ) -> list[Playable]:
        items = [tracks] if isinstance(tracks, Playable) else list(tracks)

        if not atomic:
            return [t for t in items if isinstance(t, Playable)]

        return [self._as_playable(item) for item in items]

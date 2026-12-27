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

from typing import Any, override
from unittest.mock import MagicMock

from sonolink.gateway.player._base import BasePlayer
from sonolink.models.track import Playable
from sonolink.rest.schemas.info import (
    CPUObject,
    FrameStatsObject,
    MemoryObject,
    StatsResponse,
)
from sonolink.rest.schemas.track import Track, TrackInfo


def make_playable(
    *,
    identifier: str = "test-id",
    title: str = "Test Track",
    author: str = "Test Artist",
    length: int = 180000,
    is_stream: bool = False,
    encoded: str | None = None,
    uri: str | None = "https://example.com/watch?v=test",
    source_name: str = "youtube",
) -> Playable:
    info = TrackInfo(
        identifier=identifier,
        uri=uri,
        title=title,
        author=author,
        length=length,
        position=0,
        is_seekable=not is_stream,
        is_stream=is_stream,
        source_name=source_name,
    )
    data = Track(
        encoded=encoded if encoded is not None else f"encoded::{identifier}",
        info=info,
        plugin_info=None,
        user_data=None,
    )
    return Playable(client=MagicMock(), data=data)


class ConcreteTestPlayer(BasePlayer):
    @override
    def __call__(self, client: Any, channel: Any) -> ConcreteTestPlayer:
        self._guild = getattr(channel, "guild", None)
        self.client = client
        self.channel = channel
        return self

    @override
    async def on_voice_server_update(self, data: Any) -> None:
        pass

    @override
    async def on_voice_state_update(self, data: Any) -> None:
        pass

    @override
    def cleanup(self) -> None:
        pass


def make_stats(
    *,
    players: int = 0,
    playing_players: int = 0,
    uptime: int = 60000,
    system_load: float = 0.0,
    lavalink_load: float = 0.0,
    cores: int = 4,
    frame_stats: FrameStatsObject | None = None,
) -> StatsResponse:
    return StatsResponse(
        players=players,
        playing_players=playing_players,
        uptime=uptime,
        memory=MemoryObject(
            free=1_000_000,
            used=500_000,
            allocated=1_500_000,
            reservable=2_000_000,
        ),
        cpu=CPUObject(
            cores=cores,
            system_load=system_load,
            lavalink_load=lavalink_load,
        ),
        frame_stats=frame_stats,
    )

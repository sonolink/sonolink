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

from unittest.mock import MagicMock

import pytest

from sonolink.gateway.enums import AutoPlayMode
from sonolink.gateway.node import Node
from sonolink.models.settings import HistorySettings

from ..helpers import ConcreteTestPlayer


class TestPlayerInitialization:
    def test_player_starts_with_empty_queue(
        self, test_player: ConcreteTestPlayer
    ) -> None:
        assert len(test_player.queue) == 0

    def test_player_starts_idle(self, test_player: ConcreteTestPlayer) -> None:
        assert test_player.current is None
        assert test_player.is_playing is False
        assert test_player.paused is False

    def test_player_default_volume(self, test_player: ConcreteTestPlayer) -> None:
        assert test_player.volume == 100


class TestPlayerAutoplay:
    def test_autoplay_disabled_by_default(
        self, test_player: ConcreteTestPlayer
    ) -> None:
        assert test_player.autoplay is AutoPlayMode.DISABLED

    def test_autoplay_requires_history(self, node: Node, mock_guild: MagicMock) -> None:
        player = ConcreteTestPlayer(
            node=node, history_settings=HistorySettings(enabled=False)
        )
        player._guild = mock_guild
        with pytest.raises(RuntimeError, match="disabled history"):
            player.autoplay = AutoPlayMode.ENABLED

    def test_autoplay_settable_when_history_enabled(
        self, test_player: ConcreteTestPlayer
    ) -> None:
        test_player.autoplay = AutoPlayMode.ENABLED
        assert test_player.autoplay is AutoPlayMode.ENABLED


class TestPlayerGuildRequired:
    def test_guild_raises_before_binding(self, node: Node) -> None:
        player = ConcreteTestPlayer(node=node)
        with pytest.raises(AttributeError):
            _ = player.guild

    def test_node_raises_when_unbound_and_guild_is_set(
        self, mock_guild: MagicMock
    ) -> None:
        player = ConcreteTestPlayer(node=None)
        player._guild = mock_guild
        with pytest.raises(RuntimeError, match="not attached to a node"):
            _ = player.node

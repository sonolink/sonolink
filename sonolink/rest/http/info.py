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

from typing import TYPE_CHECKING, cast

import msgspec

from ..schemas import info

if TYPE_CHECKING:
    from .base import HTTPClient


class InfoHTTPMixin:
    """Mixin for Info related HTTP operations."""

    async def lavalink_info(self: HTTPClient) -> info.InfoResponse:
        url = "/info"
        res = await self.request("GET", url)
        return msgspec.json.decode(res, type=info.InfoResponse)

    async def version(
        self: HTTPClient,
    ) -> info.VersionResponse:
        url = "/version"
        res = await self.request("GET", url)
        return cast(bytes, res).decode()

    async def stats(self: HTTPClient) -> info.StatsResponse:
        url = "/stats"
        res = await self.request("GET", url)
        return msgspec.json.decode(res, type=info.StatsResponse)

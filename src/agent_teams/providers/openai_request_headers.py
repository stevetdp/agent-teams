# -*- coding: utf-8 -*-
from __future__ import annotations

from collections.abc import Mapping, Sequence

from agent_teams.providers.model_config import ModelRequestHeader


def request_headers_to_dict(
    headers: Sequence[ModelRequestHeader],
) -> dict[str, str]:
    return {header.name: header.value for header in headers}


def merge_request_headers(
    base_headers: Mapping[str, str],
    request_headers: Sequence[ModelRequestHeader],
) -> dict[str, str]:
    merged = dict(base_headers)
    merged.update(request_headers_to_dict(request_headers))
    return merged

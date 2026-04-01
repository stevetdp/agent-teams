# -*- coding: utf-8 -*-
from __future__ import annotations

import logging
from collections.abc import Mapping, Sequence

from agent_teams.logger import get_logger, log_event
from agent_teams.providers.model_config import ModelRequestHeader

LOGGER = get_logger(__name__)


def request_headers_to_dict(
    headers: Sequence[ModelRequestHeader],
) -> dict[str, str]:
    resolved: dict[str, str] = {}
    for header in headers:
        resolved[header.name] = header.value
        if header.name.casefold() != "authorization":
            continue
        if header.name == "Authorization":
            log_event(
                LOGGER,
                logging.INFO,
                event="providers.authorization_header_override",
                message="Custom Authorization header is configured and will override API key authentication.",
                payload={"header_name": header.name},
            )
            continue
        log_event(
            LOGGER,
            logging.WARNING,
            event="providers.authorization_header_override_casing",
            message="Custom authorization header uses non-canonical casing and may not override API key authentication.",
            payload={"header_name": header.name},
        )
    return resolved


def merge_request_headers(
    base_headers: Mapping[str, str],
    request_headers: Sequence[ModelRequestHeader],
) -> dict[str, str]:
    merged = dict(base_headers)
    merged.update(request_headers_to_dict(request_headers))
    return merged

from __future__ import annotations

import logging

import agent_teams.providers.openai_request_headers as header_module
from agent_teams.providers.model_config import ModelRequestHeader


def test_request_headers_to_dict_logs_authorization_override() -> None:
    recorded: list[tuple[int, str, str, dict[str, object] | None]] = []

    def fake_log_event(
        _logger: object,
        level: int,
        *,
        event: str,
        message: str,
        payload: dict[str, object] | None = None,
        duration_ms: int | None = None,
        exc_info: object = None,
    ) -> None:
        _ = (duration_ms, exc_info)
        recorded.append((level, event, message, payload))

    original_log_event = header_module.log_event
    header_module.log_event = fake_log_event
    try:
        headers = header_module.request_headers_to_dict(
            (ModelRequestHeader(name="Authorization", value="Bearer override-token"),)
        )
    finally:
        header_module.log_event = original_log_event

    assert headers == {"Authorization": "Bearer override-token"}
    assert recorded == [
        (
            logging.INFO,
            "providers.authorization_header_override",
            "Custom Authorization header is configured and will override API key authentication.",
            {"header_name": "Authorization"},
        )
    ]


def test_request_headers_to_dict_warns_for_noncanonical_authorization_casing() -> None:
    recorded: list[tuple[int, str, str, dict[str, object] | None]] = []

    def fake_log_event(
        _logger: object,
        level: int,
        *,
        event: str,
        message: str,
        payload: dict[str, object] | None = None,
        duration_ms: int | None = None,
        exc_info: object = None,
    ) -> None:
        _ = (duration_ms, exc_info)
        recorded.append((level, event, message, payload))

    original_log_event = header_module.log_event
    header_module.log_event = fake_log_event
    try:
        headers = header_module.request_headers_to_dict(
            (ModelRequestHeader(name="authorization", value="Bearer override-token"),)
        )
    finally:
        header_module.log_event = original_log_event

    assert headers == {"authorization": "Bearer override-token"}
    assert recorded == [
        (
            logging.WARNING,
            "providers.authorization_header_override_casing",
            "Custom authorization header uses non-canonical casing and may not override API key authentication.",
            {"header_name": "authorization"},
        )
    ]

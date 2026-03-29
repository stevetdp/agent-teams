# -*- coding: utf-8 -*-
from __future__ import annotations

from collections.abc import Callable

from pydantic import JsonValue
from typing import cast

from agent_teams.mcp.mcp_models import McpConfigScope
from agent_teams.mcp.mcp_registry import McpRegistry
from agent_teams.mcp.mcp_status_models import McpLoadStatus
from agent_teams.sessions.runs.runtime_config import RuntimeConfig
from agent_teams.skills.pack_registry import SkillPackRegistry
from agent_teams.skills.skill_hub_models import SkillHubConfigCatalog
from agent_teams.skills.skill_registry import SkillRegistry


class ConfigStatusService:
    def __init__(
        self,
        *,
        get_runtime: Callable[[], RuntimeConfig],
        get_mcp_registry: Callable[[], McpRegistry],
        get_skill_registry: Callable[[], SkillRegistry],
        get_proxy_status: Callable[[], dict[str, JsonValue]],
        get_mcp_load_status: Callable[[], McpLoadStatus] | None = None,
        get_skill_pack_registry: Callable[[], SkillPackRegistry] | None = None,
        get_skill_hub_config: Callable[[], SkillHubConfigCatalog] | None = None,
    ) -> None:
        self._get_runtime: Callable[[], RuntimeConfig] = get_runtime
        self._get_mcp_registry: Callable[[], McpRegistry] = get_mcp_registry
        self._get_skill_registry: Callable[[], SkillRegistry] = get_skill_registry
        self._get_proxy_status: Callable[[], dict[str, JsonValue]] = get_proxy_status
        self._get_mcp_load_status: Callable[[], McpLoadStatus] | None = get_mcp_load_status
        self._get_skill_pack_registry: Callable[[], SkillPackRegistry] | None = (
            get_skill_pack_registry
        )
        self._get_skill_hub_config: Callable[[], SkillHubConfigCatalog] | None = (
            get_skill_hub_config
        )

    def get_config_status(self) -> dict[str, JsonValue]:
        runtime = self._get_runtime()
        mcp_registry = self._get_mcp_registry()
        skill_registry = self._get_skill_registry()
        skill_pack_registry = (
            self._get_skill_pack_registry()
            if self._get_skill_pack_registry is not None
            else None
        )
        skill_hub_config = (
            self._get_skill_hub_config()
            if self._get_skill_hub_config is not None
            else None
        )
        app_mcp_server_names = [
            spec.name
            for spec in mcp_registry.list_specs()
            if spec.source == McpConfigScope.APP
        ]
        mcp_load_status = (
            self._get_mcp_load_status()
            if self._get_mcp_load_status is not None
            else McpLoadStatus(loaded=True, servers=tuple(app_mcp_server_names), error=None)
        )
        skill_summaries = [
            skill.model_dump(mode="json")
            for skill in skill_registry.list_skill_summaries()
        ]
        skill_pack_summaries = (
            [
                skill_pack.model_dump(mode="json")
                for skill_pack in skill_pack_registry.list_skill_pack_summaries()
            ]
            if skill_pack_registry is not None
            else []
        )
        status: dict[str, JsonValue] = {
            "model": cast(
                JsonValue,
                {
                    "loaded": runtime.model_status.loaded,
                    "profiles": list(runtime.model_status.profiles),
                    "error": runtime.model_status.error,
                },
            ),
            "mcp": cast(
                JsonValue,
                {
                    "loaded": mcp_load_status.loaded,
                    "servers": app_mcp_server_names,
                    "error": mcp_load_status.error,
                },
            ),
            "skills": cast(
                JsonValue,
                {
                    "loaded": True,
                    "skills": skill_summaries,
                    "packs": skill_pack_summaries,
                    "hub": (
                        skill_hub_config.model_dump(mode="json")
                        if skill_hub_config is not None
                        else None
                    ),
                },
            ),
            "proxy": self._get_proxy_status(),
        }
        return status

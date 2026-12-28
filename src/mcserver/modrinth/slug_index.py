# Modules
# Standard
import copy
import json
import logging
from datetime import UTC, datetime, timedelta
from typing import Any, TypedDict

# MCServer
from .. import paths, shared

logger = logging.getLogger(__name__)


# TypedDict
class SlugIndex(TypedDict):
    project_id: str
    updated_date: str  # ISO-8601


class SlugIndexData(TypedDict):
    format_version: int
    data: dict[str, SlugIndex]

# man idk what to name them, felt like java programmer naming things down to their molecules
def slug_index_data_migrator(old_slug_index_data: dict[str, dict[str, Any]]) -> dict[str, dict[str, SlugIndex]]:
    new_slug_index_data: dict[str, dict[str, Any]] = copy.deepcopy(old_slug_index_data)
    format_changes: list[dict] = [
        {
            "renamed": {
                "last_updated": "updated_time"
            }
        }
    ]

    for format_change in format_changes:
        # Renames
        for project_slug, slug_index_data in new_slug_index_data.items():
            new_slug_data: dict[str, Any] = {}
            for key, value in slug_index_data.items():
                renamed: dict[str, str] = format_change["renamed"]
                for renamed_from, renamed_to in renamed.items():
                    if renamed_from not in key:
                        continue

                    logger.debug(
                        f"Renamed key from '{renamed_from}' to '{renamed_to}' for {key}"
                    )
                    new_slug_data[key] = {
                        renamed_to: value[renamed_from]
                    }

            new_slug_index_data[project_slug] = new_slug_data

    return new_slug_index_data


# Variables
_slug_index: dict[str, SlugIndex] | None = None
current_format_version = 2


# Functions
def _load_slug_index() -> None:
    global _slug_index
    if _slug_index is not None:
        logger.debug("Slug index is already set, not reloading")
        return

    if not paths.slug_index_file.exists():
        logger.debug(
            f"{paths.slug_index_file} does not exist, setting _slug_index to empty dictionary"
        )
        _slug_index = {}
        return

    slug_index_json = paths.slug_index_file.read_text()

    try:
        slug_index_data = json.loads(slug_index_json)
        if not isinstance(slug_index_data, dict):
            logger.warning(
                f"{paths.slug_index_file} should be an object! Rebuilding it from scratch"
            )  # that's all I can say.
            _slug_index = {}
            return

        format_version: int | None = slug_index_data.get("format_version")
        if format_version is None:
            logger.debug("Unknown format_version, rebuilding from scratch")
            _slug_index = {}
            return

        if format_version < current_format_version:
            slug_index = slug_index_data_migrator(slug_index_data["data"])
        else:
            slug_index = slug_index_data["data"]

        _slug_index = slug_index
    except json.JSONDecodeError:
        logger.warning(
            f"{paths.slug_index_file} is corrupted! Rebuilding it from scratch"
        )  # that's all I can say.
        _slug_index = {}

    logger.debug("Loaded slug index from file")


def is_index_outdated(project_slug: str) -> bool:
    _load_slug_index()

    if _slug_index is None:
        logger.debug(
            "Slug index is 'None'"
        )  # well, idk how can this get triggered even though _load_slug_index at least set it to {}
        return True

    slug_index = _slug_index.get(project_slug)
    if slug_index is None:
        logger.debug(f"Project slug ({project_slug}) is not known yet")
        return True

    updated_time = slug_index.get("updated_time")
    if updated_time is None:
        return True

    try:
        last_updated = datetime.fromisoformat(updated_time)
    except ValueError:
        logger.debug("Invalid ISO formatted time, do not mess with it pls")
        return True

    time_now = datetime.now(tz=UTC)
    time_to_live = timedelta(days=7)
    return time_now - last_updated > time_to_live


def is_slug_indexed(project_slug: str) -> bool:
    _load_slug_index()
    global _slug_index
    if _slug_index is None:
        logger.debug("Idk how _slug_index can be None")
        _slug_index = {}

    if project_slug not in _slug_index:
        logger.debug(f"Project slug '{project_slug}' is not in the index")
        return False

    if "project_id" not in _slug_index[project_slug]:
        logger.debug(f"Project slug '{project_slug}' does not have 'project_id'")
        return False

    return True


def slug_to_id(project_slug: str) -> str:
    _load_slug_index()
    global _slug_index
    if _slug_index is None:
        logger.debug("Idk how _slug_index can be None")
        _slug_index = {}

    if project_slug not in _slug_index:
        logger.debug(f"Project slug '{project_slug}' is not in the index")
        return project_slug

    slug_index = _slug_index[project_slug]
    if "project_id" not in slug_index:
        logger.debug(f"Project slug '{project_slug}' does not have 'project_id'")
        return project_slug

    project_id = slug_index["project_id"]
    logger.debug(f"Project slug {project_slug} is project ID {project_id}")
    return project_id


def update_slug_index(project_slug: str, project_id: str):
    _load_slug_index()

    global _slug_index
    if _slug_index is None:
        _slug_index = {}

    slug_index: SlugIndex = {
        "project_id": project_id,
        "updated_date": datetime.now(tz=UTC).isoformat(),
    }

    _slug_index[project_slug] = slug_index
    logger.debug(
        f"Updated slug index for project slug {project_slug} to project ID {project_id}"
    )


def save_slug_index() -> None:
    if _slug_index is None:
        logger.debug("Slug index is not set")
        return

    paths.mcserver_cache_dir.mkdir(parents=True, exist_ok=True)

    logger.debug("Saving slug index to file")
    slug_index_data: SlugIndexData = {
        "format_version": current_format_version,
        "data": _slug_index,
    }

    shared.update_file(paths.slug_index_file, json.dumps(slug_index_data).encode())

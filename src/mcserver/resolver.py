import logging
from collections import deque
from collections.abc import Callable
from typing import TypedDict

logger = logging.getLogger(__name__)


class ProjectData(TypedDict):
    is_manual: bool
    highest_type: int | None
    dependencies: dict[str, int]
    dependents: dict[str, int]


def resolve_dependencies(
    project_ids: list[str] | str,
    get_dependencies: Callable[[str], dict[str, int]],
    process_filter: Callable[[int], bool],
) -> dict[str, ProjectData]:
    """Resolve dependency tree using 'simple' BFS
    'manual' project always get processed

    Args:
        project_ids: Projects to start with
        get_dependencies: Callback that returns a dictionary
        process_filter: Callback that returns a bool"""
    if isinstance(project_ids, str):
        project_ids = [project_ids]

    queued_projects: deque[str] = deque()
    dependency_graph: dict[str, ProjectData] = {}
    visited_projects: set[str] = set()

    for project_id in project_ids:
        project: ProjectData = {
            "is_manual": True,
            "highest_type": None,
            "dependencies": {},
            "dependents": {},
        }

        logger.debug(f"Adding project '{project_id}' to the queue")
        dependency_graph[project_id] = project
        queued_projects.append(project_id)

    while queued_projects:
        project_id = queued_projects.popleft()
        logger.debug(f"Processing project '{project_id}'")

        if project_id in visited_projects:
            logger.debug(f"Project '{project_id}' has already been visited")
            continue

        project_data = dependency_graph[project_id]
        highest_type = project_data["highest_type"]
        if (
            not project_data["is_manual"]
            and highest_type is not None
            and not process_filter(highest_type)
        ):
            logger.debug(
                f"Project '{project_id}' is skipped because highest_type did not pass process_filter: {highest_type}"
            )
            continue

        logger.debug(f"Getting dependency for project '{project_id}'")
        dependencies = get_dependencies(project_id)
        dependency_graph[project_id]["dependencies"] = dependencies

        for dependency_id, dependency_type in dependencies.items():
            logger.debug(
                f"Processing dependency '{dependency_id}' for project '{project_id}'"
            )
            if dependency_id in dependency_graph:
                dependency_project = dependency_graph[dependency_id]

                if dependency_project["highest_type"] is None:
                    dependency_project["highest_type"] = dependency_type
                else:
                    dependency_project["highest_type"] = max(
                        dependency_project["highest_type"], dependency_type
                    )

                dependency_project["dependents"][project_id] = dependency_type
            else:
                dependency_graph[dependency_id] = {
                    "is_manual": False,
                    "highest_type": dependency_type,
                    "dependencies": {},
                    "dependents": {project_id: dependency_type},
                }

            queued_projects.append(dependency_id)

        visited_projects.add(project_id)

    return dependency_graph

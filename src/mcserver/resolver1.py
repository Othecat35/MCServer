import logging
from collections import deque
from collections.abc import Callable
from typing import Literal, TypedDict

from .modrinth.typings import Dependency

logger = logging.getLogger(__name__)

type DependencyType = Literal["required", "optional", "incompatible", "embedded"]

dependency_types: dict[DependencyType, int] = {
    "embedded": 0,
    "optional": 1,
    "required": 2,
    "incompatible": 3,
}
dependency_types2: list[DependencyType] = [
    "embedded",
    "optional",
    "required",
    "incompatible",
]


class Project(TypedDict):
    is_manual: bool
    highest_type: int | None
    """If this is None, it is a manual project with no friend"""
    dependencies: dict[str, int]
    dependents: dict[str, int]


class ProjectData(TypedDict):
    project_id: str
    is_manual: bool
    highest_type: DependencyType | None
    """If this is None, it is a manual project with no friend"""
    dependencies: list[Dependency]
    dependents: list[Dependency]


# NOTE: These are just theory, or not? # because I don't know if anyone do something like this
def human_to_resolver(dependencies: list[Dependency]) -> dict[str, int]:
    resolver_dependencies: dict[str, int] = {}
    for dependency in dependencies:
        if "project_id" not in dependency or dependency["project_id"] is None:
            logger.debug("A dependency has no 'project_id' or it is None")
            continue

        resolver_dependencies[dependency["project_id"]] = dependency_types[
            dependency["dependency_type"]
        ]

    return resolver_dependencies


def resolver_to_human(dependency_graph: dict[str, Project]) -> list[ProjectData]:
    projects: list[ProjectData] = []
    for project_id, project in dependency_graph.items():
        dependencies: list[Dependency] = []
        for dependency_id, dependency_type in project["dependencies"].items():
            dependency: Dependency = {
                "project_id": dependency_id,
                "dependency_type": dependency_types2[dependency_type],
            }

            dependencies.append(dependency)

        dependents: list[Dependency] = []
        for dependency_id, dependency_type in project["dependents"].items():
            dependent: Dependency = {
                "project_id": dependency_id,
                "dependency_type": dependency_types2[dependency_type],
            }

            dependents.append(dependent)

        project_data: ProjectData = {
            "project_id": project_id,
            "is_manual": project["is_manual"],
            "highest_type": None,
            "dependencies": dependencies,
            "dependents": dependents,
        }

        if project["highest_type"] is not None:
            project_data["highest_type"] = dependency_types2[project["highest_type"]]

        projects.append(project_data)

    return projects


def resolve_dependencies(
    project_ids: list[str],
    get_dependencies: Callable[[str], dict[str, int]],
    required_only: Callable[[int], bool],
) -> dict[str, Project]:
    dependency_graph: dict[str, Project] = {}

    queue: deque[str] = deque()
    queued: set[str] = set()
    processed: set[str] = set()

    def ensure_project(
        project_id: str,
        is_manual: bool = False,
    ) -> Project:
        if project_id not in dependency_graph:
            dependency_graph[project_id] = {
                "is_manual": is_manual,
                "highest_type": None,
                "dependencies": {},
                "dependents": {},
            }
        elif is_manual:
            dependency_graph[project_id]["is_manual"] = True

        return dependency_graph[project_id]

    def enqueue(project_id: str) -> None:
        if project_id not in queued and project_id not in processed:
            queue.append(project_id)
            queued.add(project_id)

    def update_highest_type(project_id: str) -> int | None:
        project = dependency_graph[project_id]

        if not project["dependents"]:
            project["highest_type"] = None
            return None

        highest = max(project["dependents"].values())
        project["highest_type"] = highest

        return highest

    def check_conflicts(project_id: str) -> None:
        project = dependency_graph[project_id]
        incoming_types = set(project["dependents"].values())

        if (
            dependency_types["required"] in incoming_types
            and dependency_types["incompatible"] in incoming_types
        ):
            logger.warning(
                "Dependency conflict detected for %s: "
                "required and incompatible dependents exist",
                project_id,
            )

    # Register manually requested projects.
    for project_id in project_ids:
        ensure_project(project_id, is_manual=True)
        enqueue(project_id)

    # Resolve dependencies.
    while queue:
        project_id = queue.popleft()
        queued.remove(project_id)

        if project_id in processed:
            continue

        project = dependency_graph[project_id]
        highest_type = project["highest_type"]

        # Manually requested projects are always processed.
        if not project["is_manual"]:
            if highest_type is None or not required_only(highest_type):
                continue

        processed.add(project_id)

        logger.debug("Processing project: %s", project_id)

        dependencies = get_dependencies(project_id)

        for dependency_id, dependency_type in dependencies.items():
            dependency = ensure_project(dependency_id)

            # Record the outgoing dependency.
            project["dependencies"][dependency_id] = dependency_type

            # Record the incoming dependent.
            dependency["dependents"][project_id] = dependency_type

            # Recalculate the strongest incoming dependency type.
            old_highest = dependency["highest_type"]
            new_highest = update_highest_type(dependency_id)

            check_conflicts(dependency_id)

            if old_highest != new_highest:
                logger.debug(
                    "Updated %s: %s -> %s",
                    dependency_id,
                    dependency_types2[old_highest]
                    if old_highest is not None else None,
                    dependency_types2[new_highest]
                    if new_highest is not None else None,
                )

            # Only required dependencies enter the processing queue.
            if new_highest is not None and required_only(new_highest):
                enqueue(dependency_id)

    return dependency_graph


def required_only(dependency_type: int) -> bool:
    return dependency_type == dependency_types["required"]


def test_dependencies(project_id: str) -> dict[str, int]:
    dependencies = {
        "embeddium": [{"project_id": "sodium", "dependency_type": "incompatible"}],
        "fabric-api": [],
        "jade": [
            {"project_id": "fabric-api", "dependency_type": "required"},
            {"project_id": "jei", "dependency_type": "optional"},
        ],
        "jei": [],
        "just-enough-resources-jer": [
            {"project_id": "jei", "dependency_type": "required"}
        ],
        "origins": [{"project_id": "fabric-api", "dependency_type": "required"}],
        "pehkui": [{"project_id": "fabric-api", "dependency_type": "required"}],
        "podium": [{"project_id": "sodium", "dependency_type": "required"}],
        "sodium": [],
        "thdilos-fox-origin-expanded": [
            {"project_id": "thdilos-fox-origin", "dependency_type": "required"},
            {"project_id": "pehkui", "dependency_type": "required"},
            {"project_id": "origins", "dependency_type": "required"},
        ],
        "thdilos-fox-origin": [
            {"project_id": "pehkui", "dependency_type": "required"},
            {"project_id": "origins", "dependency_type": "required"},
        ],
    }

    return human_to_resolver(dependencies[project_id])


def main():
    logging.basicConfig(level=logging.DEBUG)
    import json

    print(
        json.dumps(
            resolve_dependencies(
                ["embeddium", "podium"],
                test_dependencies,
                required_only,
            ),
            indent=2,
        )
    )


if __name__ == "__main__":
    main()

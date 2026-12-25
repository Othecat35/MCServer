import unittest

from mcserver import resolver

dependency_sample: dict[str, dict[str, int]] = {
    "embeddium": {"sodium": 3},
    "fabric-api": {},
    "jade": {"fabric-api": 2, "jei": 1},
    "jei": {},
    "just-enough-resources-jer": {"jei": 2},
    "origins": {"fabric-api": 2},
    "pehkui": {"fabric-api": 2},
    "podium": {"sodium": 2},
    "sodium": {},
    "thdilos-fox-origin-expanded": {"thdilos-fox-origin": 2, "pehkui": 2, "origins": 2},
    "thdilos-fox-origin": {"pehkui": 2, "origins": 2},
}


def get_dependencies(project_id: str) -> dict[str, int]:
    return dependency_sample[project_id]


def required_only(dependency_type: int) -> bool:
    return dependency_type == 2


class TestResolver(unittest.TestCase):
    def test_no_dependency(self):
        resolved_dependencies: dict[str, resolver.ProjectData] = (
            resolver.resolve_dependencies("fabric-api", get_dependencies, required_only)
        )

        expected_dependencies: dict[str, resolver.ProjectData] = {
            "fabric-api": {
                "is_manual": True,
                "highest_type": None,
                "dependencies": {},
                "dependents": {},
            },
        }

        self.assertEqual(
            resolved_dependencies,
            expected_dependencies,
        )

    def test_one_optional_dependency(self):
        resolved_dependencies: dict[str, resolver.ProjectData] = (
            resolver.resolve_dependencies("jade", get_dependencies, required_only)
        )

        expected_dependencies: dict[str, resolver.ProjectData] = {
            "jade": {
                "is_manual": True,
                "highest_type": None,
                "dependencies": {"fabric-api": 2, "jei": 1},
                "dependents": {},
            },
            "fabric-api": {
                "is_manual": False,
                "highest_type": 2,
                "dependencies": {},
                "dependents": {
                    "jade": 2
                },
            },
            "jei": {
                "is_manual": False,
                "highest_type": 1,
                "dependencies": {},
                "dependents": {"jade": 1},
            },
        }

        self.assertEqual(
            resolved_dependencies,
            expected_dependencies,
        )

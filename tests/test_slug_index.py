import unittest
import logging
from typing import Any, TypedDict

from mcserver.modrinth import slug_index


class SlugIndexData(TypedDict):
    format_version: int
    data: dict[str, dict[str, Any]]

old_slug_index_data: SlugIndexData = {
    "format_version": 1,
    "data": {
        "thdilos-fox-origin": {
            "project_id": "9qGn08Dr",
            "last_updated": "2026-11-28T05:57:51.267668+00:00"
        },
        "thdilos-fox-origin-expanded": {
            "project_id": "CbsRGXBx",
            "last_updated": "2026-11-28T05:57:51.267676+00:00"
        }
    }
}

new_slug_index_data: SlugIndexData = {
    "format_version": 1,
    "data": {
        "thdilos-fox-origin": {
            "project_id": "9qGn08Dr",
            "updated_time": "2026-11-28T05:57:51.267668+00:00"
        },
        "thdilos-fox-origin-expanded": {
            "project_id": "CbsRGXBx",
            "updated_time": "2026-11-28T05:57:51.267676+00:00"
        }
    }
}

logging.basicConfig(level=logging.DEBUG)

class TestResolver(unittest.TestCase):
    def test_migrator(self):
        migrated_slug_index_data = slug_index.slug_index_data_migrator(old_slug_index_data["data"])
        self.assertDictEqual(migrated_slug_index_data, new_slug_index_data)
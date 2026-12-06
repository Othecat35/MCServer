from typing import TypedDict


class MinecraftVersion(TypedDict):
    minimum_java_version: int

# Da versions are separated by major version
version_metadata: dict[str, MinecraftVersion] = {
    "1.16": {
        "minimum_java_version": 8
    },

    "1.17": {
        "minimum_java_version": 16
    },

    "1.18": {
        "minimum_java_version": 17
    },

    "1.19": {
        "minimum_java_version": 17
    },

    "1.20.1": {
        "minimum_java_version": 17
    },
    "1.20.5": {
        "minimum_java_version": 21
    },
    "1.21.11": {
        "minimum_java_version": 21
    },

    "26.1": {
        "minimum_java_version": 25
    },
    "26.1.1": {
        "minimum_java_version": 25
    },
    "26.1.2": {
        "minimum_java_version": 25
    },
    "26.2": {
        "minimum_java_version": 25
    },
    "26.3": {
        "minimum_java_version": 25
    }
}

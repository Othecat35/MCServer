import copy
import logging
import shlex
import shutil
from argparse import Namespace
from pathlib import Path

from .. import __version__, config, paths, shared, state
from ..metadata import set_metadata
from ..modrinth.shared import SearchSortIndex

logger: logging.Logger = logging.getLogger(__name__)


def initialize_server(args: Namespace) -> int:
    paths.update_working_dir(args.directory)

    # CLI arguments
    game_version: str = args.game_version

    loader_name: str = args.loader_name
    loader_version: str | None = args.loader_version

    java_path: str | None = args.java_path
    java_args: str | None = args.java_args
    server_args: str | None = args.server_args

    min_ram: int = args.min_ram
    max_ram: int = args.max_ram

    search_limit: int = args.search_limit
    sort_index: SearchSortIndex = args.sort_index

    parsed_java_args: list[str] = []
    if java_args is not None:
        parsed_java_args = shlex.split(java_args or "")

    parsed_server_args: list[str] = []
    if server_args is not None:
        parsed_server_args = shlex.split(server_args or "")

    # Validation
    if java_path is None:
        which_java: str | None = shutil.which("java")
        if which_java is None:
            logger.error("Can't find 'java' binary, is Java installed?")
            return 1

        java_executable: Path = Path(which_java)
        logger.info(f"Java executable is: '{java_executable}'")
    else:
        java_executable: Path = Path(java_path)
        if not java_executable.exists():
            logger.error(f"'[{java_executable}' does not exist, is Java installed?")
            return 1

    if min_ram > max_ram:
        logger.error("Minimum RAM cannot be larger than maximum RAM")
        return 1

    # Is first initializing
    is_first_initialize = not paths.metadata_file.exists()

    if not is_first_initialize:
        logger.info("Server is already initialized, exiting...")
        return 1

    _, project_directory = shared.get_loader_context(loader_name)

    # Special loader version
    if loader_name == "vanilla":
        loader_version = None

    # Special latest game_version
    if game_version in ["latest", "latest-release", "latest-snapshot"]:
        from ..mojang import manifest as mojang_manifest

        match game_version:
            case "latest" | "latest-release":
                logger.info("Fetching the latest release version for Minecraft...")
                game_version = mojang_manifest.get_latest_release_version()
                logger.info(f"Latest Minecraft release version is: {game_version}")
            case "latest-snapshot":
                logger.info("Fetching the latest snapshot version for Minecraft...")
                game_version = mojang_manifest.get_latest_snapshot_version()
                logger.info(f"Latest Minecraft snapshot version is: {game_version}")

    # Special latest loader_version
    if loader_version == "latest":
        match loader_name:
            # Mod Loaders
            case "fabric":
                logger.info("Fetching the latest version for Fabric Loader...")
                from ..fabricmc import meta as fabricmc_meta

                loader_versions = fabricmc_meta.get_loader_versions()
                for version in loader_versions:
                    if version["is_stable"]:
                        loader_version = version["loader_version"]
                        break

                logger.info(f"Latest Fabric loader version is: {loader_version}")
            # case "legacy_fabric":
            #     pass
            case "quilt":
                logger.info("Fetching the latest version for Quilt Loader...")
                from ..quiltmc import meta as quiltmc_meta

                loader_versions = quiltmc_meta.get_loader_versions()
                latest_quilt_version = loader_versions[0]
                loader_version = str(latest_quilt_version["loader_version"])
                logger.info(f"Latest Quilt loader version is: {loader_version}")
            # Plugin Loader
            case "paper":
                logger.info("Fetching the latest version for Paper...")
                from ..papermc import api as papermc_api

                latest_paper_version = papermc_api.get_latest_project_build(
                    "paper", game_version
                )
                loader_version = str(latest_paper_version["build_id"])
                logger.info(f"Latest Paper build version is: {loader_version}")
            case "purpur":
                logger.info("Fetching the latest version for Purpur...")
                from ..purpurmc import api as purpurmc_api

                latest_purpur_version = purpurmc_api.get_latest_project_build(
                    "purpur", game_version
                )
                loader_version = str(latest_purpur_version["build_id"])
                logger.info(f"Latest Purpur build version is: {loader_version}")

            case _:
                logger.error(f"Unknown loader: {loader_name}")
                return 1

        if loader_version == "latest":
            logger.error("No stable version found")
            return 1

    paths.mcserver_dir.mkdir(exist_ok=True)
    state.set_state("initializing_server")

    paths.configs_dir.mkdir(exist_ok=True)
    paths.tempfiles_dir.mkdir(exist_ok=True)

    paths.modrinth_dir.mkdir(exist_ok=True)
    paths.project_records_dir.mkdir(exist_ok=True)

    if project_directory is not None:
        project_directory.mkdir(exist_ok=True)

    # Write configuration to file
    for config_name in shared.default_configs:
        configuration = shared.default_configs[config_name]
        default_config = copy.deepcopy(configuration["config_data"])

        config_override: dict = {}
        match config_name:
            case "launcher":
                config_override = {
                    "java_path": str(java_executable),
                    "ram": {"min": min_ram, "max": max_ram},
                    "command_args": {
                        "java": parsed_java_args,
                        "jarfile": parsed_server_args,
                    },
                }

            case "modrinth":
                config_override = {
                    "search_limit": search_limit,
                    "sort_index": sort_index,
                }

            case "server":
                config_override = {
                    "game_version": game_version,
                    "loader": {"name": loader_name, "version": loader_version},
                }

        config_data = shared.merge_dict(default_config, config_override)
        try:
            config.write_config(
                config_name, configuration["format_version"], config_data
            )
        except FileExistsError:
            if is_first_initialize:
                logger.debug(f"Configuration file {config_name} already exists")
            else:
                logger.info(
                    f"Configuration for '{config_name}' already exist, skipping..."
                )

    set_metadata(__version__)
    logger.info("Initialized server configurations.")

    return 0

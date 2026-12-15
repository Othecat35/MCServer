import json
import logging
import os
from argparse import Namespace
from pathlib import Path

from .. import paths, state

logger = logging.getLogger(__name__)


def start_server(args: Namespace) -> int:
    paths.update_working_dir(args.directory)
    # Check MCServer status
    if not paths.state_file.parent.exists():
        logger.error("Directory '.mcserver'  not exist, is MCServer initialized?")
        return 1

    current_state = state.get_state()
    if current_state["is_active"]:
        error_message = "There's another active MCServer process"
        if "action" in current_state:
            error_message += f" ({current_state['action']})"
        error_message += " running"

        if "process_id" in current_state:
            error_message += f" with process ID: {current_state['process_id']}"
        error_message += "."

        logger.error(error_message)
        return 1

    # Set state
    state.set_state("server_running")

    from .. import config, shared

    # Load configs
    launcher_config = config.read_config(
        "launcher", shared.default_configs["launcher"]["format_version"]
    )

    memory_config = launcher_config["ram"]

    java_path_config: str | None = launcher_config.get("java_path")
    if java_path_config is not None:
        java_path: Path = Path(launcher_config["java_path"])
        if not java_path.exists():
            logger.error(f"'{java_path}' not found, is Java installed?")
            return 1
    else:
        import shutil

        java_path_which: str | None = shutil.which("java")
        if java_path_which is None:
            logger.error("'java' not found, is Java installed?")
            return 1

        logger.debug(
            f"Configuration file for 'launcher' does not have 'java_path', using {java_path_which}"
        )
        java_path: Path = Path(java_path_which)

    # Check stuff
    if memory_config["min"] > memory_config["max"]:
        logger.error("Minimum RAM is bigger than maximum RAM")
        return 1

    jarfile = paths.working_dir / Path(launcher_config["jarfile"]).name

    command_args_config: dict[str, list[str]] | None = launcher_config.get(
        "command_args"
    )

    if command_args_config is not None:
        java_args: list[str] = command_args_config["java"]
        jarfile_args: list[str] = command_args_config["jarfile"]
    else:
        logger.debug("Configuration file for 'launcher' does not have 'command_args'.")
        java_args: list[str] = []
        jarfile_args: list[str] = []

    # Download jarfile
    if not jarfile.exists():
        from .. import networking

        server_config = config.read_config(
            "server", shared.default_configs["server"]["format_version"]
        )
        game_version = server_config["game_version"]
        server_loader = server_config["loader"]

        loader_name = server_loader["name"]
        loader_version = server_loader["version"]

        if loader_name != "vanilla" and loader_version is None:
            logger.error("Loader version cannot be null")
            return 1

        match loader_name:
            # Mod loaders
            case "fabric":
                from ..fabricmc import meta as fabricmc_meta

                logger.info(
                    f"Downloading Fabric loader {loader_version} for Minecraft version {game_version}..."
                )
                networking.download(
                    fabricmc_meta.download_url(game_version, loader_version, "1.1.2"),
                    jarfile,
                )

            # case "quilt":
            #     from ..quiltmc import meta
            #     log.info(f"Downloading Quilt loader {loader_version} for Minecraft version {game_version}...")
            #     networking.download(meta., jarfile)

            # case "legacy-fabric":
            #     pass

            # Plugin loaders
            case "paper":
                from ..papermc import api as papermc_api

                logger.info(
                    f"Downloading Paper build {loader_version} for Minecraft version {game_version}..."
                )

                download_prop = papermc_api.get_project_build(
                    "paper", game_version, loader_version
                )["download_props"]["server:default"]
                networking.download(
                    download_prop["download_url"],
                    jarfile,
                    hashes={"sha256": download_prop["file_hashes"]["sha256"]},
                )
            case "purpur":
                from ..purpurmc import api as purpurmc_api

                logger.info(
                    f"Downloading Purpur build {loader_version} for Minecraft version {game_version}..."
                )
                project_build = purpurmc_api.get_project_build(
                    "purpur", game_version, loader_version
                )
                networking.download(
                    purpurmc_api.download_url("purpur", game_version, loader_version),
                    jarfile,
                    hashes={"md5": project_build["artifact_md5"]},
                )

            # Vanilla
            case "vanilla":
                from ..mojang import manifest as mojang_manifest

                logger.info(f"Downloading vanilla Minecraft version {game_version}...")

                version_manifest = mojang_manifest.get_version_manifest()[
                    "game_versions"
                ]
                package_url = None
                for version in version_manifest:
                    if version["version_id"] == game_version:
                        package_url = version["package_url"]
                        break

                if package_url is None:
                    logger.error(f"Minecraft version not found: {game_version}")
                    return 1

                package_data = networking.request(package_url)["text"]
                package_json = json.loads(package_data)
                version_download = package_json["downloads"]["server"]

                networking.download(
                    version_download["url"],
                    jarfile,
                    hashes={"sha1": version_download["sha1"]},
                )
            case _:
                logger.error(
                    f"Loader is not supported ({loader_name}), you may have to edit '.mcserver/configs/server.json' to fix it."
                )
                return 1

    # Run the server
    java_command_argv: list[str] = [str(java_path)]

    java_command_argv.extend(java_args)
    java_command_argv.extend(
        [
            f"-Xmx{memory_config['max']}M",
            f"-Xms{memory_config['min']}M",
            "-jar",
            str(jarfile),
        ]
    )

    if launcher_config["is_nogui"]:
        java_command_argv.append("nogui")

    java_command_argv.extend(jarfile_args)

    os.chdir(paths.working_dir)

    # Execute java
    logger.debug(f"Executing command: {' '.join(java_command_argv)}")
    os.execv(java_command_argv[0], java_command_argv)

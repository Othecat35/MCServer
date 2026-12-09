# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [4.10.0] - 2026-12-09

### Added

- `--java-args` to `init` command for specifying options for the JVM
- `--server-args` to `init` command for specifying options for the server JAR

### Fixed

- Added handler for config launcher if it is does not have the new options

## [4.9.3] - 2026-12-07

### Changed

- Renamed configuration key 'java_executable' to 'java_path' for consistency

## [4.9.2] - 2026-12-02

### Added

- More secret messages you have to find.

## [4.9.1] - 2026-11-28

### Fixed

- Make sure to change java directory to `--directory`

## [4.9.0] - 2026-11-28

### Added

- `--directory` flag to specify where the command will run
- `--java-path` flag in `init` to specify what java executable to use to run the server

## [4.8.1] - 2026-11-19

### Fixed

- Crash when running `start` command

## [4.8.0] - 2026-11-18

### Added

- `list` command to list added mods or plugins

## [4.7.4] - 2026-11-18

### Fixed

- `add` thinks every mod file already exists, now it works properly

## [4.7.3] - 2026-11-17

### Added

- `add` command now save project records, still have nothing to do with it
- Experimental 'format migrator', currently for slug_index

### Changed

- Friendlier `add` command error message

## [4.7.2] - 2026-11-17

### Changed

- Downloading mod now calculate and check hash for broken download

## [4.7.1] - 2026-11-16

### Changed

- Say goodbye to your slug indexes
- Better download progress bar

## [4.7.0] - 2026-11-13

### Changed

- `whitelist add` and `op grant` create the respective file if not exust
- added '[optional]' in help for `whitelist add` and `op grant` `--online-mode`
- Error message for whitelist and op for file not found

## [4.6.0] - 2026-11-13

### Added

- Added the `add` command

## [4.5.2] - 2026-11-08

### Changed

- Correct typo in `op grant`

## [4.5.1] - 2026-11-08

### Changed

- `whitelist add/remove` and `op grant/revoke` are now atomic in writing the file.

## [4.5.0] - 2026-11-04

### Added

- `whitelist add` and `op grant` command (limited to 10 players at once for online mode for name)

### Changed

- `op revoke` and `whitelist remove` to name is now case insensitive

## [4.4.0] - 2026-11-03

### Added

- `op revoke` to revoke operator players permission based on UUIDs or names
- Player count to `whitelist list`

### Fixed

- Wrong description for `whitelist remove`
- Fixing the wrong singular text in whitelist when no whitelisted player

## [4.3.0] - 2026-11-02

### Added

- `whitelist remove` to remove players based on UUIDs or names

## [4.2.0] - 2026-11-02

### Changed

- Reorder the `search` error message between 0 result and page is smaller than asked

## [4.1.0] - 2026-11-02

### Fixed

- `search` now say "No environment"
- `search` correctly use the appropriate project type for the homepage

## [4.0.0] - 2026-10-31

### Added

- Working `show` command
- Working `search` command
- New `--game-version` and `--loader` options to the `search` command
- New `--search-sort` and `--search-limit` options to the `init` command

### Changed

- Moved `slug_index.json` to global `.mcserver` cache
- More information that the `show` command output
- Better `search` info message
- slug_index.json is now a global cache

### Fixed

- Typo in the `add` command help

## [3.0.0] - 2026-08-18

### Added

- Command to stop the Minecraft server
- Paper and Purpur server software
- Metadata to keep information of what version of MCServer is used
- State to keep information of a running MCServer to avoid conflicting command
- Listing whitelisted players
- Listing operator players

### Changed

- Uh... add, search, and show, are being worked on (they're not available for now)
- The codebase is now bigger with small gain (for the user)

## [2.0.0] - 2026-06-14

### Changed

- Separate the project index data to metadata and relationship

### Fixed

- Fetching list of ids when it is not needed

## [1.13.16] - 2026-06-11

### Fixed

- An unknown bug

## [1.13.15] - 2026-06-11

### Added

- Error class when there's no file in a project version

### Fixed

- The slug_to_id function to use existing format
- The Modrinth API base to use https instead of http

### Removed

- Unused error class

## [1.13.14] - 2026-06-11

### Changed

- Revert code changes

## [1.13.13] - 2026-06-11

### Changed

- Code

## [1.13.12] - 2026-06-05

### Changed

- Refactor some code

## [1.13.11] - 2026-05-29

### Changed

- Code structure to be modular with zipapp
- Rename project index directory to `project_indexes`

### Fixed

- Error class name inconsistency

## [1.13.10] - 2026-05-16

### Fixed

- Missing `mods` directory when adding mod
- Crash when using `--no-filter` option on `search`
- Invalid code in an error

## [1.13.9] - 2026-05-11

### Added

- Error message for adding projects that doesn't have version for current server

### Fixed

- Error when adding project (invalid value)

## [1.13.8] - 2026-04-29

### Fixed

- Revert Modrinth API base URL

## [1.13.7] - 2026-04-29

### Added

- Code type hinting
- `fetch_project_versions` is more close to Modrinth docs

### Fixed

- The width of the wrapped text always be 80, now it is terminal width

## [1.13.6] - 2026-04-27

### Added

- Check to make sure only adding slug -> id for required and incompatible only

### Changed

- Some commands description in help

### Fixed

- Remove unused data in an error message

## [1.13.5] - 2026-04-25

### Fixed

- Crash when searching project in a vanilla/no config setup

## [1.13.4] - 2026-04-25

### Fixed

- Why so many bug fixes?

## [1.13.3] - 2026-04-25

### Fixed

- The previous bug again

## [1.13.2] - 2026-04-25

### Fixed

- Error name not reflecting changes

## [1.13.1] - 2026-04-25

### Fixed

- It now doesn't try to make mods/ or projects/ directory for "vanilla" server

## [1.13.0] - 2026-04-24

### Added

- Preparing to support plugins
- Slug to ID cache, reducing API call

### Changed

- EULA agreement sentence
- Improved confirmation prompt

## [1.12.2] - 2026-04-14

### Fixed

- Revert Modrinth API URL back to normal

## [1.12.1] - 2026-04-14

### Added

- Create `mods_index` directory when running `init`

## [1.12.0] - 2026-04-14

### Added

- Mod indexing functionality

### Changed

- Better mod conflict error
- Faster mod resolving

[unreleased]: https://github.com/Othecat35/MCServer/compare/v4.10.0...HEAD
[4.10.0]: https://github.com/Othecat35/MCServer/compare/v4.9.3...v4.10.0
[4.9.3]: https://github.com/Othecat35/MCServer/compare/v4.9.2...v4.9.3
[4.9.2]: https://github.com/Othecat35/MCServer/compare/v4.9.1...v4.9.2
[4.9.1]: https://github.com/Othecat35/MCServer/compare/v4.9.0...v4.9.1
[4.9.0]: https://github.com/Othecat35/MCServer/compare/v4.8.1...v4.9.0
[4.8.1]: https://github.com/Othecat35/MCServer/compare/v4.8.0...v4.8.1
[4.8.0]: https://github.com/Othecat35/MCServer/compare/v4.7.4...v4.8.0
[4.7.4]: https://github.com/Othecat35/MCServer/compare/v4.7.3...v4.7.4
[4.7.3]: https://github.com/Othecat35/MCServer/compare/v4.7.2...v4.7.3
[4.7.2]: https://github.com/Othecat35/MCServer/compare/v4.7.1...v4.7.2
[4.7.1]: https://github.com/Othecat35/MCServer/compare/v4.7.0...v4.7.1
[4.7.0]: https://github.com/Othecat35/MCServer/compare/v4.6.0...v4.7.0
[4.6.0]: https://github.com/Othecat35/MCServer/compare/v4.5.2...v4.6.0
[4.5.2]: https://github.com/Othecat35/MCServer/compare/v4.5.1...v4.5.2
[4.5.1]: https://github.com/Othecat35/MCServer/compare/v4.5.0...v4.5.1
[4.5.0]: https://github.com/Othecat35/MCServer/compare/v4.4.0...v4.5.0
[4.4.0]: https://github.com/Othecat35/MCServer/compare/v4.3.0...v4.4.0
[4.3.0]: https://github.com/Othecat35/MCServer/compare/v4.2.0...v4.3.0
[4.2.0]: https://github.com/Othecat35/MCServer/compare/v4.1.0...v4.2.0
[4.1.0]: https://github.com/Othecat35/MCServer/compare/v4.0.0...v4.1.0
[4.0.0]: https://github.com/Othecat35/MCServer/compare/v3.0.0...v4.0.0
[3.0.0]: https://github.com/Othecat35/MCServer/compare/v2.0.0...v3.0.0
[2.0.0]: https://github.com/Othecat35/MCServer/compare/v1.13.16...v2.0.0
[1.13.16]: https://github.com/Othecat35/MCServer/compare/v1.13.15...v1.13.16
[1.13.15]: https://github.com/Othecat35/MCServer/compare/v1.13.14...v1.13.15
[1.13.14]: https://github.com/Othecat35/MCServer/compare/v1.13.13...v1.13.14
[1.13.13]: https://github.com/Othecat35/MCServer/compare/v1.13.12...v1.13.13
[1.13.12]: https://github.com/Othecat35/MCServer/compare/v1.13.11...v1.13.12
[1.13.11]: https://github.com/Othecat35/MCServer/compare/v1.13.10...v1.13.11
[1.13.10]: https://github.com/Othecat35/MCServer/compare/v1.13.9...v1.13.10
[1.13.9]: https://github.com/Othecat35/MCServer/compare/v1.13.8...v1.13.9
[1.13.8]: https://github.com/Othecat35/MCServer/compare/v1.13.7...v1.13.8
[1.13.7]: https://github.com/Othecat35/MCServer/compare/v1.13.6...v1.13.7
[1.13.6]: https://github.com/Othecat35/MCServer/compare/v1.13.5...v1.13.6
[1.13.5]: https://github.com/Othecat35/MCServer/compare/v1.13.4...v1.13.5
[1.13.4]: https://github.com/Othecat35/MCServer/compare/v1.13.3...v1.13.4
[1.13.3]: https://github.com/Othecat35/MCServer/compare/v1.13.2...v1.13.3
[1.13.2]: https://github.com/Othecat35/MCServer/compare/v1.13.1...v1.13.2
[1.13.1]: https://github.com/Othecat35/MCServer/compare/v1.13.0...v1.13.1
[1.13.0]: https://github.com/Othecat35/MCServer/compare/v1.12.2...v1.13.0
[1.12.2]: https://github.com/Othecat35/MCServer/compare/v1.12.1...v1.12.2
[1.12.1]: https://github.com/Othecat35/MCServer/compare/v1.12.0...v1.12.1
[1.12.0]: https://github.com/Othecat35/MCServer/compare/v1.11.8...v1.12.0

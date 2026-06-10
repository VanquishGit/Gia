# Database Setup Commands

<cite>
**Referenced Files in This Document**
- [cli.py](file://asinRanking/src/asin_ranking/cli.py)
- [db.py](file://asinRanking/src/asin_ranking/db.py)
- [config.py](file://asinRanking/src/asin_ranking/config.py)
- [pyproject.toml](file://asinRanking/pyproject.toml)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)

## Introduction
This document explains the database setup commands in the CLI interface, focusing on the init-db command that creates the SQLite database and applies the schema. It covers command syntax, the initialization process, file system requirements, and configuration options for customizing the database location. Practical examples demonstrate setting up the database in different environments, verification steps, and cleanup procedures. Guidance on file permissions and storage requirements is also included.

## Project Structure
The CLI is implemented in a single Python package with three core modules:
- CLI entrypoint and argument parsing
- Database initialization and migrations
- Application path resolution and directory creation

```mermaid
graph TB
CLI["CLI Module<br/>Command definitions and parsers"] --> Config["Config Module<br/>Path resolution and directory creation"]
CLI --> DB["DB Module<br/>Connection, migrations, schema"]
DB --> SQLite["SQLite Database File"]
Config --> FS["Filesystem<br/>Root, data, exports directories"]
```

**Diagram sources**
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [config.py:19-36](file://asinRanking/src/asin_ranking/config.py#L19-L36)
- [db.py:275-292](file://asinRanking/src/asin_ranking/db.py#L275-L292)

**Section sources**
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [config.py:19-36](file://asinRanking/src/asin_ranking/config.py#L19-L36)
- [db.py:275-292](file://asinRanking/src/asin_ranking/db.py#L275-L292)

## Core Components
- init-db command: Creates the SQLite database file and applies schema migrations. It prints the absolute path to the database upon completion.
- Path resolution: Determines the application root, data directory, exports directory, and database file path based on arguments and environment.
- Directory creation: Ensures required directories exist before connecting to the database.
- Database connection and migrations: Establishes a connection with foreign keys enabled and WAL journal mode, then applies migrations to reach the target schema version.

Key behaviors:
- The database file defaults to a SQLite file under the data directory within the application root.
- The application root can be overridden via a command-line option or an environment variable.
- The database file path can be overridden via a command-line option.

**Section sources**
- [cli.py:28-31](file://asinRanking/src/asin_ranking/cli.py#L28-L31)
- [cli.py:16-19](file://asinRanking/src/asin_ranking/cli.py#L16-L19)
- [config.py:19-30](file://asinRanking/src/asin_ranking/config.py#L19-L30)
- [db.py:275-292](file://asinRanking/src/asin_ranking/db.py#L275-L292)

## Architecture Overview
The init-db workflow connects the CLI, configuration, and database modules to produce a ready-to-use SQLite database.

```mermaid
sequenceDiagram
participant User as "User"
participant CLI as "CLI Parser"
participant Resolver as "Path Resolver"
participant FS as "Filesystem"
participant DB as "DB Manager"
participant SQLite as "SQLite Engine"
User->>CLI : Run "init-db" with optional "--app-home" and "--db"
CLI->>Resolver : resolve_app_paths(app_home, db)
Resolver-->>CLI : AppPaths(root, data_dir, exports_dir, db_path)
CLI->>FS : ensure_app_dirs(data_dir, exports_dir, db.parent)
CLI->>DB : ensure_db(db_path)
DB->>SQLite : connect_db(db_path)
DB->>DB : apply_migrations()
DB-->>CLI : Connection
CLI->>CLI : close connection
CLI-->>User : "Database ready at <absolute db path>"
```

**Diagram sources**
- [cli.py:28-31](file://asinRanking/src/asin_ranking/cli.py#L28-L31)
- [cli.py:16-19](file://asinRanking/src/asin_ranking/cli.py#L16-L19)
- [config.py:33-36](file://asinRanking/src/asin_ranking/config.py#L33-L36)
- [db.py:275-292](file://asinRanking/src/asin_ranking/db.py#L275-L292)

## Detailed Component Analysis

### Command Syntax and Options
- Command: init-db
- Purpose: Create the SQLite database and schema, then report the database location.
- Options:
  - --app-home: Application home directory. Defaults to the current working directory if not provided.
  - --db: Absolute or relative path to the SQLite database file. If omitted, defaults under the data directory.

Verification:
- On success, the CLI prints the absolute path to the database file.

**Section sources**
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [cli.py:28-31](file://asinRanking/src/asin_ranking/cli.py#L28-L31)
- [config.py:19-30](file://asinRanking/src/asin_ranking/config.py#L19-L30)

### Database Initialization Process
- Resolve paths: Compute the application root, data directory, exports directory, and database file path.
- Ensure directories: Create data, exports, and database parent directories if missing.
- Connect and migrate: Open the database with foreign keys enabled and WAL journal mode, then apply migrations to reach the target schema version.
- Close connection: Release the database handle after ensuring readiness.
- Report outcome: Print the absolute path to the database file.

```mermaid
flowchart TD
Start(["init-db invoked"]) --> Resolve["Resolve app paths<br/>root, data, exports, db"]
Resolve --> EnsureDirs["Ensure directories exist"]
EnsureDirs --> Connect["Connect to DB<br/>foreign_keys ON, WAL"]
Connect --> CheckVersion{"Schema version OK?"}
CheckVersion --> |Yes| Done["Close connection"]
CheckVersion --> |No| Apply["Apply migrations<br/>increment user_version"]
Apply --> Done
Done --> Print["Print 'Database ready at <absolute path>'"]
Print --> End(["Exit"])
```

**Diagram sources**
- [cli.py:28-31](file://asinRanking/src/asin_ranking/cli.py#L28-L31)
- [config.py:33-36](file://asinRanking/src/asin_ranking/config.py#L33-L36)
- [db.py:275-292](file://asinRanking/src/asin_ranking/db.py#L275-L292)

**Section sources**
- [cli.py:28-31](file://asinRanking/src/asin_ranking/cli.py#L28-L31)
- [db.py:275-292](file://asinRanking/src/asin_ranking/db.py#L275-L292)

### File System Requirements
- Application root: Determined by --app-home or the ASIN_RANKING_HOME environment variable, otherwise the current working directory.
- Data directory: Under the application root; holds the SQLite database file by default.
- Exports directory: Under the application root; used for generated exports.
- Database file: By default, located at <data>/asin_ranking.sqlite3; can be overridden via --db.

Permissions:
- The process must have read/write permissions to the application root and its subdirectories.
- The database file must be writable to allow schema updates and future writes.

Storage:
- Initial footprint is minimal; growth depends on imported datasets and scoring runs.

**Section sources**
- [config.py:19-30](file://asinRanking/src/asin_ranking/config.py#L19-L30)
- [config.py:33-36](file://asinRanking/src/asin_ranking/config.py#L33-L36)
- [db.py:275-292](file://asinRanking/src/asin_ranking/db.py#L275-L292)

### Configuration Options: --app-home and --db
- --app-home: Sets the application root directory. Used to compute data and exports locations and to resolve a relative --db.
- --db: Overrides the default database file path. Can be absolute or relative to the application root.

Environment variable:
- ASIN_RANKING_HOME: If provided, it serves as the application root when --app-home is not specified.

**Section sources**
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [config.py:19-30](file://asinRanking/src/asin_ranking/config.py#L19-L30)

### Practical Examples

- Initialize in current working directory with default database location:
  - Command: asin-ranking init-db
  - Behavior: Creates <cwd>/data/asin_ranking.sqlite3 and applies schema.

- Initialize with explicit application root:
  - Command: asin-ranking --app-home /opt/asin-ranking init-db
  - Behavior: Uses /opt/asin-ranking as root; database at /opt/asin-ranking/data/asin_ranking.sqlite3.

- Initialize with custom database path:
  - Command: asin-ranking --db /var/lib/asin-ranking.db init-db
  - Behavior: Uses /var/lib/asin-ranking.db regardless of app-home.

- Initialize with environment variable:
  - Command: ASIN_RANKING_HOME=/srv/asinranking asin-ranking init-db
  - Behavior: Same as specifying --app-home=/srv/asinranking.

Verification:
- After running init-db, confirm the printed absolute path exists and is writable.
- Optionally open the database file with an SQLite client to verify schema presence.

Cleanup:
- Remove the database file to reset the environment.
- Optionally remove the data and exports directories to clean up related artifacts.

**Section sources**
- [cli.py:142-215](file://asinRanking/src/asin_ranking/cli.py#L142-L215)
- [config.py:19-30](file://asinRanking/src/asin_ranking/config.py#L19-L30)

## Dependency Analysis
The CLI orchestrates path resolution and database initialization. The database module encapsulates connection and migration logic.

```mermaid
graph LR
CLI["cli.py"] --> Config["config.py"]
CLI --> DB["db.py"]
DB --> SQLite["SQLite Engine"]
Config --> FS["Filesystem"]
```

**Diagram sources**
- [cli.py:16-19](file://asinRanking/src/asin_ranking/cli.py#L16-L19)
- [config.py:19-36](file://asinRanking/src/asin_ranking/config.py#L19-L36)
- [db.py:275-292](file://asinRanking/src/asin_ranking/db.py#L275-L292)

**Section sources**
- [cli.py:16-19](file://asinRanking/src/asin_ranking/cli.py#L16-L19)
- [config.py:19-36](file://asinRanking/src/asin_ranking/config.py#L19-L36)
- [db.py:275-292](file://asinRanking/src/asin_ranking/db.py#L275-L292)

## Performance Considerations
- Journal mode: The database uses WAL mode, which improves concurrency and write performance.
- Foreign keys: Enabled to maintain referential integrity during migrations and operations.
- Migration granularity: Incremental migrations minimize downtime and allow safe upgrades.

[No sources needed since this section provides general guidance]

## Troubleshooting Guide

Common issues and resolutions:
- Permission denied when creating the database:
  - Ensure the process has write permissions to the application root and data directory.
  - Verify the target filesystem supports SQLite file creation.

- Database path does not exist:
  - Confirm the resolved path is correct by checking the printed absolute path.
  - Use --db to specify an absolute path if relative resolution is ambiguous.

- Schema mismatch or upgrade failures:
  - Re-run init-db to ensure migrations are applied.
  - Check that the database file is not locked by another process.

- Environment variable conflicts:
  - If both --app-home and ASIN_RANKING_HOME are set, --app-home takes precedence.

Verification steps:
- Confirm the database file exists at the reported path.
- Attempt to open the database with an SQLite client to verify schema presence.

Cleanup:
- Delete the database file to reset the environment.
- Optionally remove the data and exports directories.

**Section sources**
- [db.py:275-292](file://asinRanking/src/asin_ranking/db.py#L275-L292)
- [config.py:19-30](file://asinRanking/src/asin_ranking/config.py#L19-L30)

## Conclusion
The init-db command streamlines database setup by resolving application paths, ensuring directories exist, and applying schema migrations. With --app-home and --db, you can tailor the database location to various environments. Follow the verification and cleanup procedures to maintain a healthy state and troubleshoot issues effectively.
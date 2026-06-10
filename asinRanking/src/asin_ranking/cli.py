from __future__ import annotations

import argparse
from pathlib import Path
import sqlite3

from .approval import update_output_approval_status
from .config import ensure_app_dirs, resolve_app_paths
from .db import ensure_db
from .export import export_run_csv, export_run_xlsx
from .ingest import import_keepa_dataset, list_datasets
from .reference import activate_reference_set, list_reference_sets, seed_category_stats
from .scoring import list_runs, run_analysis


def _build_connection(args: argparse.Namespace) -> tuple[sqlite3.Connection, Path]:
    paths = resolve_app_paths(root=args.app_home, db_path=args.db)
    ensure_app_dirs(paths)
    return ensure_db(paths.db_path), paths.db_path


def _default_export_path(args: argparse.Namespace, filename: str) -> Path:
    paths = resolve_app_paths(root=args.app_home, db_path=args.db)
    ensure_app_dirs(paths)
    return paths.exports_dir / filename


def cmd_init_db(args: argparse.Namespace) -> None:
    connection, db_path = _build_connection(args)
    connection.close()
    print(f"Database ready at {db_path}")


def cmd_ref_seed_category_stats(args: argparse.Namespace) -> None:
    connection, _ = _build_connection(args)
    reference_id = seed_category_stats(
        connection,
        workbook_path=args.workbook,
        marketplace=args.marketplace,
        name=args.name,
        version=args.version,
        activate=not args.no_activate,
    )
    connection.close()
    print(f"Reference set {reference_id} seeded from {Path(args.workbook).resolve()}")


def cmd_ref_list(args: argparse.Namespace) -> None:
    connection, _ = _build_connection(args)
    rows = list_reference_sets(connection, marketplace=args.marketplace)
    connection.close()
    if not rows:
        print("No reference sets found.")
        return
    for row in rows:
        active = "*" if row["is_active"] else " "
        print(f'{active} id={row["id"]} version={row["version"]} marketplace={row["marketplace"]} categories={row["category_count"]}')


def cmd_ref_activate(args: argparse.Namespace) -> None:
    connection, _ = _build_connection(args)
    activate_reference_set(connection, args.reference_set_id)
    connection.close()
    print(f"Reference set {args.reference_set_id} is now active.")


def cmd_import_dataset(args: argparse.Namespace) -> None:
    connection, _ = _build_connection(args)
    dataset_id = import_keepa_dataset(connection, csv_path=args.csv, query_path=args.query, name=args.name)
    connection.close()
    print(f"Dataset imported with id={dataset_id}")


def cmd_list_datasets(args: argparse.Namespace) -> None:
    connection, _ = _build_connection(args)
    rows = list_datasets(connection)
    connection.close()
    if not rows:
        print("No datasets found.")
        return
    for row in rows:
        print(f'id={row["id"]} name={row["name"]} rows={row["row_count"]} locale={row["locale"]} imported_at={row["imported_at"]}')


def cmd_analyze(args: argparse.Namespace) -> None:
    connection, _ = _build_connection(args)
    run_id = run_analysis(connection, dataset_id=args.dataset_id, reference_set_id=args.reference_set_id, profile_name=args.profile)
    connection.close()
    print(f"Analysis completed with run_id={run_id}")


def cmd_list_runs(args: argparse.Namespace) -> None:
    connection, _ = _build_connection(args)
    rows = list_runs(connection)
    connection.close()
    if not rows:
        print("No runs found.")
        return
    for row in rows:
        print(f'id={row["id"]} dataset={row["dataset_name"]} status={row["status"]} entities={row["entity_count"]} brands={row["brand_count"]}')


def cmd_export_xlsx(args: argparse.Namespace) -> None:
    connection, _ = _build_connection(args)
    output = Path(args.output).resolve() if args.output else _default_export_path(args, f"run-{args.run_id}.xlsx")
    destination = export_run_xlsx(connection, args.run_id, output)
    connection.close()
    print(f"XLSX exported to {destination}")


def cmd_export_csv(args: argparse.Namespace) -> None:
    connection, _ = _build_connection(args)
    output = Path(args.output).resolve() if args.output else _default_export_path(args, f"run-{args.run_id}.csv")
    destination = export_run_csv(connection, args.run_id, output)
    connection.close()
    print(f"CSV exported to {destination}")


def cmd_update_approval_status(args: argparse.Namespace) -> None:
    destination, matched, approval_count = update_output_approval_status(
        args.output_workbook,
        args.approval_dataset,
        destination=args.destination,
        sheet_name=args.sheet,
    )
    print(f"Approval statuses updated in {destination}")
    print(f"Matched {matched} output rows from {approval_count} approval ASINs")


def cmd_run(args: argparse.Namespace) -> None:
    connection, _ = _build_connection(args)
    dataset_id = import_keepa_dataset(connection, csv_path=args.csv, query_path=args.query, name=args.name)
    run_id = run_analysis(connection, dataset_id=dataset_id, reference_set_id=args.reference_set_id, profile_name=args.profile)
    output = Path(args.output).resolve() if args.output else _default_export_path(args, f"run-{run_id}.xlsx")
    destination = export_run_xlsx(connection, run_id, output)
    connection.close()
    print(f"Dataset imported as id={dataset_id}")
    print(f"Analysis completed with run_id={run_id}")
    print(f"XLSX exported to {destination}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="asin-ranking", description="SQLite-backed Keepa ingestion and ASIN scoring pipeline.")
    parser.add_argument("--app-home", help="Application home directory. Defaults to the current working directory.")
    parser.add_argument("--db", help="Path to the SQLite database file.")

    subparsers = parser.add_subparsers(dest="command", required=True)

    init_db = subparsers.add_parser("init-db", help="Create the SQLite database and schema.")
    init_db.set_defaults(func=cmd_init_db)

    ref_seed = subparsers.add_parser("ref-seed-category-stats", help="Seed versioned global Keepa category stats.")
    ref_seed.add_argument("workbook", help="Path to the Keepa category stats workbook.")
    ref_seed.add_argument("--marketplace", default="co.uk")
    ref_seed.add_argument("--name")
    ref_seed.add_argument("--version")
    ref_seed.add_argument("--no-activate", action="store_true")
    ref_seed.set_defaults(func=cmd_ref_seed_category_stats)

    ref_list = subparsers.add_parser("ref-list", help="List available reference sets.")
    ref_list.add_argument("--marketplace", default=None)
    ref_list.set_defaults(func=cmd_ref_list)

    ref_activate = subparsers.add_parser("ref-activate", help="Mark a reference set as active.")
    ref_activate.add_argument("reference_set_id", type=int)
    ref_activate.set_defaults(func=cmd_ref_activate)

    import_dataset = subparsers.add_parser("import-dataset", help="Import a Keepa dataset into SQLite.")
    import_dataset.add_argument("csv", help="Path to the Keepa CSV export.")
    import_dataset.add_argument("--query", help="Optional path to the Keepa query JSON or text file.")
    import_dataset.add_argument("--name", help="Optional dataset name.")
    import_dataset.set_defaults(func=cmd_import_dataset)

    dataset_list = subparsers.add_parser("list-datasets", help="List imported datasets.")
    dataset_list.set_defaults(func=cmd_list_datasets)

    analyze = subparsers.add_parser("analyze", help="Run scoring analysis for a stored dataset.")
    analyze.add_argument("--dataset-id", type=int, required=True)
    analyze.add_argument("--reference-set-id", type=int)
    analyze.add_argument("--profile", default="default")
    analyze.set_defaults(func=cmd_analyze)

    runs = subparsers.add_parser("list-runs", help="List scoring runs.")
    runs.set_defaults(func=cmd_list_runs)

    export_xlsx = subparsers.add_parser("export-xlsx", help="Export an XLSX workbook for a run.")
    export_xlsx.add_argument("--run-id", type=int, required=True)
    export_xlsx.add_argument("--output", help="Optional output path for the workbook.")
    export_xlsx.set_defaults(func=cmd_export_xlsx)

    export_csv = subparsers.add_parser("export-csv", help="Export a flat CSV for a run.")
    export_csv.add_argument("--run-id", type=int, required=True)
    export_csv.add_argument("--output", help="Optional output path for the CSV.")
    export_csv.set_defaults(func=cmd_export_csv)

    update_approval = subparsers.add_parser(
        "update-approval-status",
        help="Merge Seller Assistant ASIN approval statuses into an existing XLS/XLSX output workbook.",
    )
    update_approval.add_argument("output_workbook", help="Path to the output analytics workbook to update.")
    update_approval.add_argument("approval_dataset", help="Path to the Seller Assistant approval dataset (.xls, .xlsx, or .csv).")
    update_approval.add_argument("--destination", help="Optional destination path. Defaults to updating the output workbook in place.")
    update_approval.add_argument("--sheet", default="Ranked Products", help="Sheet to update. Defaults to Ranked Products, or the first sheet if missing.")
    update_approval.set_defaults(func=cmd_update_approval_status)

    run = subparsers.add_parser("run", help="Import, analyze, and export in one command.")
    run.add_argument("csv", help="Path to the Keepa CSV export.")
    run.add_argument("--query", help="Optional path to the Keepa query file.")
    run.add_argument("--name", help="Optional dataset name.")
    run.add_argument("--reference-set-id", type=int)
    run.add_argument("--profile", default="default")
    run.add_argument("--output", help="Optional output path for the XLSX export.")
    run.set_defaults(func=cmd_run)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

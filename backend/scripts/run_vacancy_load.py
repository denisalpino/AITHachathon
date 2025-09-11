import argparse
import os
import re
import sys
from pathlib import Path
from typing import Dict, List
from neo4j import GraphDatabase


def read_script(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    return text


def strip_param_directives(text: str) -> str:
    """Remove Browser ':/param' directives so the driver can run the script.
    We deliberately do not parse them; CLI provides params instead.
    """
    lines = []
    for line in text.splitlines():
        if line.lstrip().startswith(":param "):
            continue
        lines.append(line)
    return "\n".join(lines)


def split_cypher_statements(text: str) -> List[str]:
    """Split text into statements using semicolons at end of line.
    Keeps it simple: split on ';' that are followed by a newline or EOF.
    Lines inside simple strings are not handled; keep scripts straightforward.
    """
    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    parts = []
    buf = []
    for line in text.split("\n"):
        if line.strip().startswith("//"):
            # keep comments with current buffer, but they don't matter for splitting
            buf.append(line)
            continue
        if line.endswith(";"):
            # end of a statement
            buf.append(line[:-1])  # drop trailing semicolon
            stmt = "\n".join(buf).strip()
            if stmt:
                parts.append(stmt)
            buf = []
        else:
            buf.append(line)
    # tail
    tail = "\n".join(buf).strip()
    if tail:
        parts.append(tail)
    # drop empty statements
    return [p for p in parts if p.strip()]


def main():
    ap = argparse.ArgumentParser(
        description="Run Neo4j load + optional embeddings using the official Neo4j Python driver."
    )
    ap.add_argument(
        "--host",
        default="bolt://localhost:7687",
        help="Bolt URI (default: bolt://localhost:7687)",
    )
    ap.add_argument(
        "--db", default="neo4j", help="Database name (Community default: neo4j)"
    )
    ap.add_argument("--user", required=True, help="Neo4j username")
    ap.add_argument("--password", required=True, help="Neo4j password")
    ap.add_argument(
        "--scripts_dir",
        default=".",
        help="Directory containing vacs.cypher and vacs_embeddings_addon.cypher",
    )
    ap.add_argument(
        "--vacs_file",
        required=True,
        help="Vacancies JSON file name inside Neo4j import/ (e.g. vacancies_test.json or full path; basename is used)",
    )
    ap.add_argument(
        "--batch_size",
        type=int,
        default=500,
        help="Batch size for apoc.periodic.iterate (default 500)",
    )
    ap.add_argument(
        "--parallel",
        type=str,
        default="false",
        choices=["true", "false", "True", "False"],
        help="Parallel flag (default false)",
    )
    ap.add_argument(
        "--retries",
        type=int,
        default=2,
        help="Retries for periodic iterate (default 2)",
    )
    ap.add_argument(
        "--add_embed",
        action="store_true",
        help="Run vacs_embeddings_addon.cypher afterwards",
    )
    ap.add_argument(
        "--dry_run", action="store_true", help="Print statements instead of executing"
    )
    args = ap.parse_args()

    scripts_dir = Path(args.scripts_dir)
    vacs_path = scripts_dir / "vacs.cypher"
    embed_path = scripts_dir / "vacs_embeddings_addon.cypher"

    if not vacs_path.exists():
        print(f"ERROR: {vacs_path} not found", file=sys.stderr)
        sys.exit(2)
    if args.add_embed and not embed_path.exists():
        print(
            f"ERROR: {embed_path} not found (required with --add-embed)",
            file=sys.stderr,
        )
        sys.exit(2)

    # Prepare parameters for vacs.cypher
    # File always must be located in neo4j/imports
    file_uri = f"file:///{args.vacs_file}"
    parallel_bool = args.parallel.lower() == "true"
    vacs_params: Dict[str, object] = {
        "files": [file_uri],
        "batchSize": args.batch_size,
        "parallel": parallel_bool,
        "retries": args.retries,
    }

    # Read and preprocess scripts
    vacs_text = strip_param_directives(read_script(vacs_path))
    vacs_statements = split_cypher_statements(vacs_text)

    embed_statements: List[str] = []
    if args.add_embed:
        embed_text = strip_param_directives(read_script(embed_path))
        embed_statements = split_cypher_statements(embed_text)

    # Dry-run mode
    if args.dry_run:
        print("---- DRY RUN ----")
        print(f"Connecting to: {args.host} db={args.db} user={args.user}")
        print("Parameters for vacs.cypher:", vacs_params)
        for i, s in enumerate(vacs_statements, 1):
            print(f"[vacs #{i}]\n{s}\n")
        if args.add_embed:
            for i, s in enumerate(embed_statements, 1):
                print(f"[embed #{i}]\n{s}\n")
        sys.exit(0)

    # Connect via driver
    driver = GraphDatabase.driver(args.host, auth=(args.user, args.password))
    try:
        # Run vacs.cypher
        with driver.session(database=args.db) as session:
            for stmt in vacs_statements:
                session.run(stmt, **vacs_params).consume()
            print("vacs.cypher completed.")

        # Optionally run embeddings
        if args.add_embed:
            embed_params: Dict[str, object] = {
                "graphName": "terms_cooccur",
                "dim": 128,
                "walkLength": 80,
                "iterations": 10,
                "returnFactor": 1.0,
                "inOutFactor": 1.0,
                "concurrency": 4,
            }
            with driver.session(database=args.db) as session:
                for stmt in embed_statements:
                    session.run(stmt, **embed_params).consume()
            print("vacs_embeddings_addon.cypher completed.")

    finally:
        driver.close()

    print("All done.")


if __name__ == "__main__":
    main()

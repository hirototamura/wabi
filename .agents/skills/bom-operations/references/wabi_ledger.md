# Wabi Ledger BOM registration and lookup

Read the target checkout's `AGENTS.md` and project README. Check the existing records and `src/wabi_ledger/cli.py` for the Store interface. For a concrete Balancing Cube example, see `docs/ja/cube_hardware_bom.md` and `docs/en/cube_configuration_catalogue.md` in Wabi Ledger. Find the actual checkout and source revisions when starting work.

## Prepare the record

- Create a `bill_of_materials` record using the existing Wabi Ledger envelope. Specify `project_id`, `product_node`, `id`, and `revision`. The Balancing Cube record stores part rows in `data.parts` and source files and hashes in `data.sources`. Use the existing `source`, `mass_sources`, and `review` fields to trace adopted values.
- For a revision of the same BOM, retain its stable `id`, assign a new `revision`, and link to the original `id` and `revision` with `derive`. Use a distinct `id` for a configuration with a separate purpose. In Balancing Cube, `cube.bom.remrc.hardware` identifies the hardware BOM and `cube.bom.remrc` identifies the historical numerical reference used by CM-04.
- Mark a proposed registration `draft`. Apply existing input-review approvals only to the inputs they cover.
- Use the existing CLI `import` command or `Store.import_records`. Track the resulting `records.json` and `manifest.json` under `store/commits/`. The Store rebuilds its SQLite index locally. Follow repository policy for source workbooks and evidence objects.

## Import and read back a revision

Run from the repository root. Set `bom_json` to the import file path and `bom_revision` to the revision to retrieve. This example targets the Balancing Cube hardware BOM.

```sh
PYTHONPATH=src python -m wabi_ledger --store projects/balancing-cube/store import "$bom_json"
```

```sh
PYTHONPATH=src python - "$bom_revision" <<'PY'
import sys
from wabi_ledger import Store

store = Store("projects/balancing-cube/store")
bom = next(
    record for record in store.records("balancing-cube", ["bill_of_materials"])
    if (record["id"], record["revision"]) == ("cube.bom.remrc.hardware", sys.argv[1])
)
for part in bom["data"]["parts"]:
    print(part["part_id"], part["name_ja"], part["quantity_reference"], sep="\t")
PY
```

Opening a Store may create a lock or index. For a read-only checkout, inspect the tracked JSON directly or copy the Store to a writable temporary directory.

## Verify the import

Read back the exact revision, check that reimporting the same record creates no duplicate, and resolve references to earlier revisions and related configurations. Run the repository's required tests. If `wabi_ledger check` stops at a missing historical evidence object, compare against the original checkout and verify the BOM in a temporary Store that includes the records it references. Report the project-wide check and the BOM-specific result separately.

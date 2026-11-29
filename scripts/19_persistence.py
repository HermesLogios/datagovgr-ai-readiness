r"""
19_persistence.py
Phase 3, step 10: M7, persistent identifier, with the second snapshot of the catalogue (DECISIONS.md #33, point e;
rules approved by the reviewer on 29 November 2026).

What it does, in order:
  1. Reads the two snapshots of the catalogue (the first, data/raw/catalog_2026-10-24.jsonl.gz, and the second, given
     with --second) and matches every dataset by its identifier, and every resource of a dataset present in both by
     the identifier of the resource. The bundle of the portal (the ZIP of all the files, which the portal itself
     generates) is left out, as in 04_metadata_checks.py. The address of a resource is its url, as in M7.
  2. Sorts the changes of every dataset present in both snapshots:
       - the same resource at another address: a file of the portal with another file name at the end of its
         address, another host, or another address on the same host (path, query or scheme);
       - a resource removed and a resource of the same name added in its place, that is a record created again:
         at a new address or at the same address;
       - a resource removed without a resource of the same name in its place, and a resource added;
       - a dataset renamed: the same identifier under another name.
     A dataset only in the first snapshot was removed from the catalogue; when a dataset only in the second snapshot
     has its name, it was created again under a new identifier.
  3. Proposes the final score of M7 for the 36 datasets of the sample, from the score of the first snapshot
     (data/processed/metadata_checks_<first date>.csv, written by 04_metadata_checks.py):
       - rule a: a resource at another host, at another address on the same host, or created again at a new address
         has an address that changes, so the dataset scores at most 1;
       - rule b: a record created again at the same address keeps the address of the data: no change of the score;
       - rule c: a file of the portal with another file name keeps its address, since the portal serves the file by
         the identifier of the resource: no change of the score;
       - rule d: a resource removed without a resource of the same name is a withdrawn file, not an address that
         changes: no change of the score;
       - rule e: a renamed dataset keeps its identifier and the address built on it: no change of the score;
       - rule f: a dataset removed from the catalogue is not scored again.
     The score of M7 on the second snapshot alone (data/processed/metadata_checks_<second date>.csv) is shown
     beside it, as a check.
  4. Counts the changes over the catalogue, for the study. The scores of M7 of the catalogue stay those of the first
     snapshot (rule g).
  5. Writes:
       - data/processed/persistence_sample_<date>.csv, one row per dataset of the sample;
       - data/processed/persistence_catalogue_<date>.csv, one row per dataset of either snapshot;
       - outputs/persistence_<date>/summary.md.

The scores are proposals; they become final after the review recorded in DECISIONS.md.

Usage (from the project root, with the .venv activated), after 01_snapshot.py and 04_metadata_checks.py on the
second snapshot:
    python scripts\19_persistence.py --second data\raw\catalog_2026-11-25.jsonl.gz

Only the snapshots and the tables of the repository are read; no request is sent to the portal or to any other site.
Code licence: EUPL-1.2
"""

from __future__ import annotations

import argparse
import csv
import importlib.util
import sys
from collections import Counter
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parent.parent
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
OUT_DIR = ROOT / "outputs"
METADATA_CHECKS = ROOT / "scripts" / "04_metadata_checks.py"
FIRST_SNAPSHOT = RAW_DIR / "catalog_2026-10-24.jsonl.gz"
SAMPLE_FILE = PROCESSED_DIR / "sample.csv"

BOTH, FIRST_ONLY, SECOND_ONLY = "both", "first snapshot only", "second snapshot only"

# Kinds of change of the resources of a dataset between the two snapshots (columns of the tables).
SAME_ADDRESS = "same_address"
PORTAL_FILE_RENAMED = "portal_file_renamed"
OTHER_HOST = "other_host"
OTHER_ADDRESS = "other_address_same_host"
RECREATED_NEW = "recreated_new_address"
RECREATED_SAME = "recreated_same_address"
REMOVED = "removed_resources"
ADDED = "added_resources"
CHANGES = [SAME_ADDRESS, PORTAL_FILE_RENAMED, OTHER_HOST, OTHER_ADDRESS, RECREATED_NEW, RECREATED_SAME, REMOVED,
           ADDED]
ADDRESS_CHANGES = (OTHER_HOST, OTHER_ADDRESS, RECREATED_NEW)          # rule a
KEPT_ELSEWHERE = (PORTAL_FILE_RENAMED, OTHER_HOST, OTHER_ADDRESS)     # the same resource at another address
# kind of change: (description in the reports, rule that applies to it)
DESCRIPTIONS = {
    SAME_ADDRESS: ("same resource, same address", "-"),
    PORTAL_FILE_RENAMED: ("same resource, file of the portal with another file name", "c: no change of the score"),
    OTHER_HOST: ("same resource, another host", "a: at most 1"),
    OTHER_ADDRESS: ("same resource, another address on the same host", "a: at most 1"),
    RECREATED_NEW: ("record created again under the same name, at a new address", "a: at most 1"),
    RECREATED_SAME: ("record created again under the same name, at the same address", "b: no change of the score"),
    REMOVED: ("resource removed, without a resource of the same name in its place", "d: no change of the score"),
    ADDED: ("resource added", "-"),
}
SCORES = (2, 1, 0)
SHOWN_ORGANISATIONS = 10

CHANGE_COLUMNS = ["resources_first", "resources_second", *CHANGES, "renamed", "address_changed"]
SAMPLE_COLUMNS = [
    "sample_id", "title", "address", "score_first", "reason_first", "score_second", *CHANGE_COLUMNS,
    "proposed_score", "score_changed", "reason",
]
CATALOGUE_COLUMNS = [
    "id", "name", "name_second", "title", "organisation", "presence", "same_name_other_id", "score_first",
    "score_second", *CHANGE_COLUMNS,
]
NO_CHANGES = {column: "" for column in CHANGE_COLUMNS}


def relative(path: Path) -> str:
    try:
        return path.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return str(path)


def read_table(path: Path) -> list[dict]:
    if not path.exists():
        raise SystemExit(f"File not found: {relative(path)}")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def write_table(path: Path, rows: list[dict], columns: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def load_metadata_checks():
    """The script of the metadata checks as a module, for its reading of the snapshots and its rules of addresses."""
    spec = importlib.util.spec_from_file_location("metadata_checks", METADATA_CHECKS)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def fmt_int(number) -> str:
    return f"{int(number):,}"


def fmt_share(part: int, whole: int) -> str:
    return f"{100 * part / whole:.1f}%" if whole else "n/a"


def as_score(text) -> int | None:
    value = str(text or "").strip()
    return int(float(value)) if value else None


def read_snapshot(module, path: Path) -> dict[str, dict]:
    """The datasets of a snapshot, with what the comparison needs: name, title, organisation and resources."""
    if not path.exists():
        raise SystemExit(f"Snapshot not found: {relative(path)}")
    datasets = {}
    for dataset in module.read_datasets(path):
        organisation = dataset.get("organization") or {}
        resources = {}
        for resource in module.own_resources(dataset):
            address = str(resource.get("url") or "").strip()
            name = module.visible_text(resource.get("name")).lower()
            resources[str(resource.get("id") or address)] = (name, address)
        datasets[str(dataset.get("id"))] = {
            "name": dataset.get("name") or "",
            "title": module.visible_text(dataset.get("title")),
            "organisation": organisation.get("title") or "",
            "resources": resources,
        }
    return datasets


def host_of(address: str) -> str:
    """The host of an address as in M7: lower case, without user, port or "www."."""
    host = urlsplit(address).netloc.lower().rsplit("@", 1)[-1].split(":")[0]
    return host[4:] if host.startswith("www.") else host


def change_of_address(module, old: str, new: str) -> str:
    """The kind of change of a resource kept with its identifier at another address."""
    if (module.PORTAL_DOWNLOAD.search(urlsplit(old).path) and module.PORTAL_DOWNLOAD.search(urlsplit(new).path)
            and old.split("/download/", 1)[0] == new.split("/download/", 1)[0]):
        return PORTAL_FILE_RENAMED
    if host_of(old) != host_of(new):
        return OTHER_HOST
    return OTHER_ADDRESS


def compare_resources(module, first: dict[str, tuple[str, str]], second: dict[str, tuple[str, str]]) -> Counter:
    """The change of every resource of one dataset between the two snapshots, counted by kind.

    A resource of the first snapshot that the second does not have is matched by its name (lower case, single
    spaces, not empty) with the resources that the second snapshot adds."""
    counts = Counter({kind: 0 for kind in CHANGES})
    for resource_id in first.keys() & second.keys():
        old, new = first[resource_id][1], second[resource_id][1]
        counts[SAME_ADDRESS if old == new else change_of_address(module, old, new)] += 1
    removed = [first[resource_id] for resource_id in first.keys() - second.keys()]
    added = [second[resource_id] for resource_id in second.keys() - first.keys()]
    added_addresses: dict[str, set[str]] = {}
    for name, address in added:
        if name:
            added_addresses.setdefault(name, set()).add(address)
    for name, address in removed:
        if name and name in added_addresses:
            counts[RECREATED_SAME if address in added_addresses[name] else RECREATED_NEW] += 1
        else:
            counts[REMOVED] += 1
    removed_names = {name for name, _ in removed if name}
    counts[ADDED] += sum(1 for name, _ in added if not name or name not in removed_names)
    return counts


def compare_snapshots(module, first: dict, second: dict) -> dict[str, Counter]:
    """The comparison of the resources of every dataset present in both snapshots."""
    return {dataset_id: compare_resources(module, first[dataset_id]["resources"], second[dataset_id]["resources"])
            for dataset_id in first.keys() & second.keys()}


def address_changed(counts: Counter) -> bool:
    return any(counts[kind] for kind in ADDRESS_CHANGES)


def describe(counts: Counter, kinds) -> str:
    return "; ".join(f"{DESCRIPTIONS[kind][0]}: {counts[kind]}" for kind in kinds if counts[kind])


def dataset_changes(first_record: dict, second_record: dict, counts: Counter) -> dict:
    """The columns of the changes of one dataset present in both snapshots."""
    row = {"resources_first": len(first_record["resources"]), "resources_second": len(second_record["resources"])}
    row.update({kind: counts[kind] for kind in CHANGES})
    row["renamed"] = "yes" if first_record["name"] != second_record["name"] else "no"
    row["address_changed"] = "yes" if address_changed(counts) else "no"
    return row


def propose(sample: dict, check: dict, score_second: int | None, changes: dict | None, counts: Counter | None,
            dates: tuple[str, str]) -> dict:
    """The proposed final score of M7 for one dataset of the sample, with the changes and the rule that decides it."""
    score_first = as_score(check.get("m7_score"))
    if score_first is None:
        raise SystemExit(f"No score of M7 for {sample['sample_id']} in the table of the metadata checks of {dates[0]}")
    reason_first = check.get("m7_reason", "")
    row = {
        "sample_id": sample["sample_id"],
        "title": sample.get("title", ""),
        "address": sample.get("url", ""),
        "score_first": score_first,
        "reason_first": reason_first,
        "score_second": "" if score_second is None else score_second,
    }
    if counts is None:
        row.update(NO_CHANGES)
        proposed = score_first
        reason = f"not in the second snapshot of {dates[1]}: the score of {dates[0]} stays (rule f)"
    else:
        row.update(changes)
        what = describe(counts, ADDRESS_CHANGES)
        if address_changed(counts) and score_first == 2:
            proposed = 1
            reason = f"address changed between {dates[0]} and {dates[1]} ({what}): at most 1 (rule a)"
        elif address_changed(counts):
            proposed = score_first
            reason = f"{reason_first}; confirmed by the comparison of {dates[0]} and {dates[1]} ({what}; rule a)"
        else:
            proposed = score_first
            reason = f"no address changed between {dates[0]} and {dates[1]}; {reason_first}"
        notes = [f"{DESCRIPTIONS[kind][0]}: {counts[kind]} (rule {rule}, no change of the score)"
                 for kind, rule in ((RECREATED_SAME, "b"), (PORTAL_FILE_RENAMED, "c"), (REMOVED, "d")) if counts[kind]]
        if changes["renamed"] == "yes":
            notes.append("dataset renamed (rule e, no change of the score)")
        if counts[ADDED]:
            notes.append(f"{DESCRIPTIONS[ADDED][0]}: {counts[ADDED]}")
        if notes:
            reason += "; " + "; ".join(notes)
    row.update({
        "proposed_score": proposed,
        "score_changed": "yes" if proposed != score_first else "no",
        "reason": reason,
    })
    return row


def catalogue_rows(first: dict, second: dict, comparisons: dict[str, Counter], scores_first: dict[str, int | None],
                   scores_second: dict[str, int | None]) -> list[dict]:
    """One row per dataset of either snapshot, with the changes of its resources where it is in both."""
    first_only = {first[i]["name"]: i for i in first.keys() - second.keys()}
    second_only = {second[i]["name"]: i for i in second.keys() - first.keys()}
    rows = []
    for dataset_id in sorted(first.keys() | second.keys()):
        in_first, in_second = dataset_id in first, dataset_id in second
        record = first.get(dataset_id) or second.get(dataset_id)
        if in_first and in_second:
            presence, other_id = BOTH, ""
        elif in_first:
            presence, other_id = FIRST_ONLY, second_only.get(record["name"], "")
        else:
            presence, other_id = SECOND_ONLY, first_only.get(record["name"], "")
        score_first = scores_first.get(dataset_id) if in_first else None
        score_second = scores_second.get(dataset_id) if in_second else None
        row = {
            "id": dataset_id,
            "name": record["name"],
            "name_second": second[dataset_id]["name"] if in_second else "",
            "title": record["title"],
            "organisation": record["organisation"],
            "presence": presence,
            "same_name_other_id": other_id,
            "score_first": "" if score_first is None else score_first,
            "score_second": "" if score_second is None else score_second,
        }
        if presence == BOTH:
            row.update(dataset_changes(first[dataset_id], second[dataset_id], comparisons[dataset_id]))
        else:
            row.update(NO_CHANGES)
            row["resources_first" if in_first else "resources_second"] = len(record["resources"])
        rows.append(row)
    return rows


def md_link(title: str, address: str) -> str:
    text = (title or address).replace("|", "/").replace("[", "(").replace("]", ")")
    return f"[{text}]({address})" if address else text


def md_cell(text) -> str:
    return str(text).replace("|", "/")


def portal_address(name: str) -> str:
    return f"https://data.gov.gr/dataset/{name}" if name else ""


def build_summary(dates: tuple[str, str], snapshot_names: tuple[str, str], catalogue: list[dict],
                  sample_rows: list[dict]) -> str:
    presence = Counter(row["presence"] for row in catalogue)
    both = [row for row in catalogue if row["presence"] == BOTH]
    removed = sorted((row for row in catalogue if row["presence"] == FIRST_ONLY),
                     key=lambda r: (r["organisation"], r["title"]))
    created_again = [row for row in removed if row["same_name_other_id"]]
    renamed = sorted((row for row in both if row["renamed"] == "yes"), key=lambda r: (r["organisation"], r["title"]))
    changed = [row for row in both if row["address_changed"] == "yes"]
    changed_from_2 = [row for row in changed if row["score_first"] == 2]
    first_scores = [row["score_first"] for row in catalogue if row["presence"] != SECOND_ONLY and row["score_first"] != ""]
    below_2 = sum(1 for score in first_scores if score < 2)
    other_alone = Counter((row["score_first"], row["score_second"]) for row in both
                          if row["score_first"] != row["score_second"])

    lines = [
        f"# Persistent identifier (M7) with the second snapshot, {dates[0]} and {dates[1]}",
        "",
        f"Comparison of the snapshots `{snapshot_names[0]}` and `{snapshot_names[1]}` by the identifier of every "
        "dataset and of every resource (`DECISIONS.md` #33, point e). The bundle that the portal generates is left out. "
        "Rule a: a resource at another host, at another address on the same host, or created again at a new address "
        "has an address that changes, so the dataset scores at most 1. Rules b to e: a record created again at the same "
        "address, a file of the portal with another file name, a withdrawn resource and a renamed dataset do not change "
        "the score. Rule f: datasets removed from the catalogue are not scored again. Rule g: the scores of M7 of the "
        "catalogue stay those of the first snapshot; the counts below are for the study. The scores of the sample are "
        "proposals until the review.",
        "",
        "## The two snapshots",
        "",
        "| Datasets | Count |",
        "| --- | ---: |",
        f"| in the first snapshot ({dates[0]}) | {fmt_int(presence[BOTH] + presence[FIRST_ONLY])} |",
        f"| in the second snapshot ({dates[1]}) | {fmt_int(presence[BOTH] + presence[SECOND_ONLY])} |",
        f"| in both | {fmt_int(presence[BOTH])} |",
        f"| renamed: same identifier, another name (rule e) | {fmt_int(len(renamed))} |",
        f"| only in the first: removed from the catalogue (rule f) | {fmt_int(presence[FIRST_ONLY])} |",
        f"| of these, created again under the same name with a new identifier | {fmt_int(len(created_again))} |",
        f"| only in the second: new | {fmt_int(presence[SECOND_ONLY])} |",
        "",
        "## Resources of the datasets present in both snapshots",
        "",
        "A dataset can show more than one kind of change.",
        "",
        "| Change | Rule | Datasets | Resources |",
        "| --- | --- | ---: | ---: |",
    ]
    for kind in CHANGES:
        description, rule = DESCRIPTIONS[kind]
        datasets = sum(1 for row in both if row[kind])
        resources = sum(row[kind] for row in both)
        lines.append(f"| {description} | {rule} | {fmt_int(datasets)} | {fmt_int(resources)} |")
    differences = ", ".join(f"{first} to {second}: {count}" for (first, second), count in sorted(other_alone.items()))
    lines += [
        "",
        f"Datasets with an address that changed (rule a): {fmt_int(len(changed))}; of these, "
        f"{fmt_int(len(changed_from_2))} scored 2 in M7 on the first snapshot. The scores of the catalogue stay those of "
        f"the first snapshot (rule g): {fmt_int(below_2)} of the {fmt_int(len(first_scores))} datasets of the first "
        f"snapshot score below 2 ({fmt_share(below_2, len(first_scores))}); rule a would add "
        f"{fmt_int(len(changed_from_2))}.",
        "",
        f"M7 of each snapshot alone (`04_metadata_checks.py`), datasets in both: the same score for "
        f"{fmt_int(len(both) - sum(other_alone.values()))}, another score for {fmt_int(sum(other_alone.values()))}"
        + (f" ({differences})." if differences else "."),
        "",
        "## Records created again, by organisation",
        "",
        "Datasets in both snapshots with at least one record created again under the same name.",
        "",
        "| Organisation | At a new address (rule a) | At the same address (rule b) |",
        "| --- | ---: | ---: |",
    ]
    new_by, same_by = Counter(), Counter()
    for row in both:
        if row[RECREATED_NEW]:
            new_by[row["organisation"]] += 1
        if row[RECREATED_SAME]:
            same_by[row["organisation"]] += 1
    ranked = sorted(set(new_by) | set(same_by), key=lambda name: (-(new_by[name] + same_by[name]), name))
    for name in ranked[:SHOWN_ORGANISATIONS]:
        lines.append(f"| {md_cell(name) or '-'} | {fmt_int(new_by[name])} | {fmt_int(same_by[name])} |")
    rest = ranked[SHOWN_ORGANISATIONS:]
    if rest:
        lines.append(f"| other organisations ({fmt_int(len(rest))}) | {fmt_int(sum(new_by[n] for n in rest))} | "
                     f"{fmt_int(sum(same_by[n] for n in rest))} |")
    lines += [
        f"| all | {fmt_int(sum(new_by.values()))} | {fmt_int(sum(same_by.values()))} |",
        "",
        "## Same resource at another address",
        "",
        "| Dataset | Organisation | Change | Rule |",
        "| --- | --- | --- | --- |",
    ]
    for row in sorted((r for r in both if any(r[kind] for kind in KEPT_ELSEWHERE)),
                      key=lambda r: (r["organisation"], r["title"])):
        kinds = [kind for kind in KEPT_ELSEWHERE if row[kind]]
        rules = ", ".join(sorted({DESCRIPTIONS[kind][1].split(":")[0] for kind in kinds}))
        lines.append(f"| {md_link(row['title'], portal_address(row['name_second']))} | {md_cell(row['organisation'])} | "
                     f"{describe(Counter({kind: row[kind] for kind in kinds}), kinds)} | {rules} |")
    lines += [
        "",
        "## Renamed datasets",
        "",
        "| Dataset | Organisation | Name on the first snapshot | Name on the second snapshot |",
        "| --- | --- | --- | --- |",
    ]
    for row in renamed:
        lines.append(f"| {md_link(row['title'], portal_address(row['name_second']))} | {md_cell(row['organisation'])} | "
                     f"{row['name']} | {row['name_second']} |")
    lines += [
        "",
        "## Datasets removed from the catalogue",
        "",
        "Addresses as on the first snapshot.",
        "",
        "| Dataset | Organisation | Created again under the same name |",
        "| --- | --- | --- |",
    ]
    for row in removed:
        again = f"yes, identifier {row['same_name_other_id']}" if row["same_name_other_id"] else "no"
        lines.append(f"| {md_link(row['title'], portal_address(row['name']))} | {md_cell(row['organisation'])} | {again} |")

    first = Counter(row["score_first"] for row in sample_rows)
    alone = Counter(row["score_second"] for row in sample_rows)
    proposed = Counter(row["proposed_score"] for row in sample_rows)
    lines += [
        "",
        "## The sample",
        "",
        "| Score | First snapshot | Second snapshot alone | Proposed |",
        "| --- | ---: | ---: | ---: |",
    ]
    for score in SCORES:
        lines.append(f"| {score} | {first[score]} | {alone[score]} | {proposed[score]} |")
    lines += [
        "",
        "| Dataset | Title | Address changed | First snapshot | Second snapshot alone | Proposed | Reason |",
        "| --- | --- | --- | ---: | ---: | ---: | --- |",
    ]
    for row in sample_rows:
        lines.append(f"| {row['sample_id']} | {md_link(row['title'], row['address'])} | {row['address_changed'] or '-'} | "
                     f"{row['score_first']} | {row['score_second']} | {row['proposed_score']} | {md_cell(row['reason'])} |")
    lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description="M7, persistent identifier, with the second snapshot of the catalogue.")
    parser.add_argument("--first", type=Path, default=FIRST_SNAPSHOT, help="first snapshot (default: 2026-10-24)")
    parser.add_argument("--second", type=Path, required=True, help="second snapshot, e.g. data/raw/catalog_2026-11-25.jsonl.gz")
    args = parser.parse_args(argv)

    module = load_metadata_checks()
    first_path = args.first if args.first.is_absolute() else ROOT / args.first
    second_path = args.second if args.second.is_absolute() else ROOT / args.second
    dates = (module.snapshot_date(first_path), module.snapshot_date(second_path))
    if dates[1] <= dates[0]:
        raise SystemExit(f"The second snapshot ({dates[1]}) is not later than the first ({dates[0]}).")
    first_checks_file = PROCESSED_DIR / f"metadata_checks_{dates[0]}.csv"
    second_checks_file = PROCESSED_DIR / f"metadata_checks_{dates[1]}.csv"
    if not second_checks_file.exists():
        raise SystemExit(f"File not found: {relative(second_checks_file)}. "
                         f"Run 04_metadata_checks.py on the second snapshot first.")

    first_checks = {row["id"]: row for row in read_table(first_checks_file)}
    scores_first = {key: as_score(row.get("m7_score")) for key, row in first_checks.items()}
    scores_second = {row["id"]: as_score(row.get("m7_score")) for row in read_table(second_checks_file)}
    sample = read_table(SAMPLE_FILE)
    print(f"Snapshots: {relative(first_path)} and {relative(second_path)}")
    first = read_snapshot(module, first_path)
    second = read_snapshot(module, second_path)
    comparisons = compare_snapshots(module, first, second)

    catalogue = catalogue_rows(first, second, comparisons, scores_first, scores_second)
    sample_rows = []
    for row in sample:
        dataset_id = row["id"]
        if dataset_id not in first_checks:
            raise SystemExit(f"Dataset {row['sample_id']} is missing from the table of the metadata checks of {dates[0]}")
        counts = comparisons.get(dataset_id)
        changes = dataset_changes(first[dataset_id], second[dataset_id], counts) if counts is not None else None
        sample_rows.append(propose(row, first_checks[dataset_id], scores_second.get(dataset_id), changes, counts, dates))

    sample_file = PROCESSED_DIR / f"persistence_sample_{dates[1]}.csv"
    catalogue_file = PROCESSED_DIR / f"persistence_catalogue_{dates[1]}.csv"
    summary_file = OUT_DIR / f"persistence_{dates[1]}" / "summary.md"
    write_table(sample_file, sample_rows, SAMPLE_COLUMNS)
    write_table(catalogue_file, catalogue, CATALOGUE_COLUMNS)
    summary_file.parent.mkdir(parents=True, exist_ok=True)
    summary_file.write_text(build_summary(dates, (first_path.name, second_path.name), catalogue, sample_rows),
                            encoding="utf-8", newline="\n")

    presence = Counter(row["presence"] for row in catalogue)
    both = [row for row in catalogue if row["presence"] == BOTH]
    created_again = sum(1 for row in catalogue if row["presence"] == FIRST_ONLY and row["same_name_other_id"])
    datasets_with = {kind: sum(1 for row in both if row[kind]) for kind in CHANGES}
    changed = [row for row in both if row["address_changed"] == "yes"]
    proposed = Counter(row["proposed_score"] for row in sample_rows)
    print(f"Datasets: {fmt_int(presence[BOTH])} in both snapshots, {fmt_int(presence[SECOND_ONLY])} new, "
          f"{fmt_int(presence[FIRST_ONLY])} only in the first ({fmt_int(created_again)} created again under the same "
          f"name), {fmt_int(sum(1 for row in both if row['renamed'] == 'yes'))} renamed")
    print(f"Same resource at another address: portal file name {fmt_int(datasets_with[PORTAL_FILE_RENAMED])}, other "
          f"host {fmt_int(datasets_with[OTHER_HOST])}, other address on the same host "
          f"{fmt_int(datasets_with[OTHER_ADDRESS])} datasets")
    print(f"Records created again: at a new address {fmt_int(datasets_with[RECREATED_NEW])}, at the same address "
          f"{fmt_int(datasets_with[RECREATED_SAME])} datasets; resources removed {fmt_int(datasets_with[REMOVED])}, "
          f"added {fmt_int(datasets_with[ADDED])} datasets")
    print(f"Address changed (rule a): {fmt_int(len(changed))} datasets; with a score of 2 on the first snapshot: "
          f"{fmt_int(sum(1 for row in changed if row['score_first'] == 2))}")
    print("Sample, proposed scores of M7: " + ", ".join(f"{score}: {proposed[score]}" for score in SCORES)
          + f"; changed from the first snapshot: {sum(1 for row in sample_rows if row['score_changed'] == 'yes')}")
    print(f"Written: {relative(sample_file)}, {relative(catalogue_file)}, {relative(summary_file)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

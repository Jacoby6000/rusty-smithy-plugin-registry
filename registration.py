"""Prepare one review proposal or validate a direct PR. Never check out PR code."""

import re
import shutil
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

import contracts
import indexes
from release_verifier import https_get, verify_release
from validation import check_evidence, former_names, load_snapshot, validate_candidate


def parse_issue(issue):
    if (
        "pull_request" in issue or issue["state"] != "open"
        or not issue["title"].startswith("[Register] ")
    ):
        raise ValueError("expected an open [Register] issue")
    body = (issue["body"] or "").replace("\r\n", "\n").strip()
    match = re.fullmatch(r"### Registration request\n+```json\n(.*)\n```", body, re.S)
    if not match:
        raise ValueError("use the registration form with one fenced JSON request")
    return contracts.parse("request", match[1].encode())


def git(*args):
    return subprocess.run(
        ["git", *args], capture_output=True, check=True, timeout=120
    ).stdout


def snapshot(revision, root):
    """Copy raw Git blobs without filters, attributes, links or submodules."""
    records = git("ls-tree", "-rz", revision, "--", "registry", "plugin_db", "history")
    for record in records.split(b"\0")[:-1]:
        info, name = record.split(b"\t", 1)
        mode, kind, oid = info.split()
        path = Path(name.decode("ascii"))
        if (
            (mode, kind) != (b"100644", b"blob") or path.is_absolute()
            or ".." in path.parts or ".git" in path.parts or path.as_posix().encode() != name
        ):
            raise ValueError(f"unsafe Git entry: {name!r}")
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        with target.open("xb") as stream:
            stream.write(git("cat-file", "blob", oid.decode("ascii")))


def validate_pr(base, head, *, token=None, transport=https_get):
    """Require a current head so the reviewed snapshot is the merge result."""
    paths = git("diff", "--no-renames", "--name-only", "-z", base, head, "--").split(b"\0")[:-1]
    catalog = [p for p in paths if p.split(b"/")[0] in (b"registry", b"plugin_db", b"history")]
    if not catalog:
        return False
    if paths != catalog or b"registry/.gitkeep" in paths:
        raise ValueError("separate catalog changes from tooling, .gitkeep or other edits")
    try:
        git("merge-base", "--is-ancestor", base, head)
    except subprocess.CalledProcessError as error:
        raise ValueError("update the PR branch with current main and regenerate indexes") from error
    with TemporaryDirectory() as directory:
        before, after = Path(directory) / "base", Path(directory) / "head"
        snapshot(base, before)
        snapshot(head, after)
        validate_candidate(before, after, token=token, transport=transport)
    return True


def proposal_paths(key):
    return (
        f"registry/{key}.json", f"plugin_db/packages/{key}.json",
        "plugin_db/plugin_list_index.txt", "plugin_db/search-index.json",
    )


def prepare(before, after, request, *, token=None, transport=https_get):
    """Append in a fresh scratch directory. Return only changed UTF-8 files."""
    packages, aliases = load_snapshot(before)
    key, tag = contracts.coordinate(request)
    if key in (aliases or {}).get("aliases", {}):
        raise ValueError(f"reserved alias: {key}; use the current name")
    package = packages.get(key)
    existing = next((r for r in package["releases"] if r["tag"] == tag), None) if package else None
    verified = verify_release(
        request, packages, token=token, transport=transport,
        former_names=former_names(packages, aliases) if existing else None,
    )
    if existing:
        check_evidence(package, existing, verified)
        return {}
    if package:
        package["releases"].extend(verified["releases"])
        contracts.validate("package", package)
    else:
        package = verified

    paths = proposal_paths(key)
    shutil.copytree(before, after)
    source = after / paths[0]
    source.parent.mkdir(exist_ok=True)
    source.write_bytes(indexes.encode(package))
    indexes.update(after, check=False)
    validate_candidate(before, after, token=token, transport=transport)
    return {
        name: (after / name).read_bytes().decode()
        for name in paths
        if not (before / name).exists() or (before / name).read_bytes() != (after / name).read_bytes()
    }

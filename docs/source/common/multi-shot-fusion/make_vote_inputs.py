"""Group inspect_app results by image prefix and transpose shots for vote_app."""

import argparse
import re
from pathlib import Path

import yaml


def read_shots(source, count):
    """Optionally select exposures from a file, e.g. 1-5=result-light.yaml."""
    selection = re.fullmatch(r"(\d+)(?:-(\d+))?=(.+)", source)
    selected = None
    if selection:
        start, end, source = selection.groups()
        first, last = int(start), int(end or start)
        if not 0 <= first <= last < count:
            raise ValueError(f"Invalid shot range: {selection[0]}")
        selected = range(first, last + 1)

    images = yaml.safe_load(Path(source).read_bytes())
    if not isinstance(images, dict) or not images:
        raise ValueError(f"{source}: expected image names mapped to channel results")
    for name, results in images.items():
        match = re.fullmatch(r"([\w.-]+)_e(\d+)(?:_.*)?", str(name))
        if not match:
            raise ValueError(f"{source}: expected <group>_e<number>[_...], got {name}")
        group, index = match[1], int(match[2])
        if selected is not None and index not in selected:
            continue
        if index >= count:
            raise ValueError(f"{name}: expected e0 through e{count - 1}")
        if not isinstance(results, list) or not results:
            raise ValueError(f"{name}: missing channel results")
        yield group, index, results


def group_inputs(sources, count):
    groups = {}
    channels = None
    for source in sources:
        for group, index, results in read_shots(source, count):
            shots = groups.setdefault(group, {})
            if index in shots:
                raise ValueError(f"{group}: duplicate e{index} in {source}")
            if channels is None:
                channels = len(results)
            rows = sorted(results, key=lambda r: r["id"])
            if [r["id"] for r in rows] != list(range(channels)):
                raise ValueError(f"{group} e{index}: expected channel IDs 0..{channels - 1}")
            shots[index] = rows

    if not groups:
        raise ValueError("No matching images")
    for group, shots in groups.items():
        missing = sorted(set(range(count)) - shots.keys())
        if missing:
            raise ValueError(f"{group}: missing shots {missing}")
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-n", "--shots", type=int, required=True, help="Shots per group, starting at e0")
    parser.add_argument("sources", nargs="+", help="FILE, N=FILE or FIRST-LAST=FILE")
    args = parser.parse_args()
    if args.shots < 1:
        parser.error("Expected a positive shot count")
    try:
        groups = group_inputs(args.sources, args.shots)
        for group, shots in sorted(groups.items()):
            ordered = [shots[i] for i in range(args.shots)]
            channels = [list(row) for row in zip(*ordered)]
            name = "vote-input.yaml" if len(groups) == 1 else f"vote-input-{group}.yaml"
            with open(name, "w", encoding="utf-8") as out:
                yaml.safe_dump(channels, out, allow_unicode=True, sort_keys=False)
            print(name)
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()

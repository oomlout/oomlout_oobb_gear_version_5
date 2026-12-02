"""Build editable P1S projects for a materialized OOBB catalogue."""
import argparse
from pathlib import Path
import sys

import trimesh

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "components/print_profiles"))
from print_projects import publish_print_projects, slice_print_projects
from project_summary import SummaryPlate

from catalogue import config, records


def main(**kwargs):
    kwargs.setdefault("filter", "")
    kwargs.setdefault("slice_profiles", False)
    settings = config(ROOT)
    filename = "3dpr_solidcraft.stl" if settings.get("native_primary") else "3dpr.stl"
    plates = []
    for folder, record in records(ROOT):
        identity = record["id"]
        if not record.get("oobb_details") or kwargs["filter"] not in identity:
            continue
        source = folder / filename
        mesh = trimesh.load_mesh(source)
        label = record.get("name_proper") or identity.replace("_", " ")
        bodies = mesh.split(only_watertight=False, repair=False)
        bodies = [body for body in bodies if abs(body.volume) > 0.001]
        if not bodies or not all(body.is_volume for body in bodies):
            raise ValueError(f"Inspect the printable solids for {identity}")
        bodies.sort(key=lambda body: tuple(body.bounds[0]))
        bottom = min(body.bounds[0, 2] for body in bodies)
        for body in bodies:
            body.apply_translation([0, 0, -bottom])
        pieces = []
        for number, body in enumerate(bodies, 1):
            name = label if len(bodies) == 1 else f"{label} - piece {number}"
            pieces.append((name, body))
        plates.append(SummaryPlate(
            part_id=identity, name=label, pieces=pieces,
            source_stls=[source.relative_to(ROOT).as_posix()],
            notes="Print the supplied gear layout.", keep_layout=len(pieces) > 1,
        ))
    indexes = publish_print_projects(
        plates=plates, template=ROOT / "source_file/print_profiles/default.3mf",
        repo_root=ROOT, title=settings["title"], description=settings["summary"],
        full_catalogue=not kwargs["filter"],
    )
    if kwargs["slice_profiles"]:
        slice_print_projects(indexes)
    from catalogue import navigation
    navigation(ROOT)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--filter", default="")
    parser.add_argument("--slice", action="store_true", dest="slice_profiles")
    main(**vars(parser.parse_args()))

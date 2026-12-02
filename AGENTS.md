# OOBB gear catalogue publishing

- Use the active `parts_source/` records and canonical production STLs in `parts/`. Keep the existing gear scales, tooth counts and style variants.
- Run `python catalogue.py build` for the catalogue and printable projects. Run `python working_3mf.py --slice` to rebuild and slice the combined and per-design 3MFs. A `--filter` argument refreshes matching part projects.
- Keep the combined print summary and paginated 3MFs in `output/main/`. Each part has its own `working.3mf` and `plates.yaml` beside the production STL. Clamshell and bearing parts use one selectable object per solid in the existing print layout. Ignore zero-volume surface fragments when splitting an STL.
- Preserve print orientation, mesh dimensions and layout. The print adapter shifts the source layout vertically to the build plate. Copy each canonical STL beside its navigation leaf's README and OOMP ID and verify the bytes match.
- These are standalone catalogue parts. Use the part READMEs for fitting notes and do not generate assembly books for them. Run `python catalogue.py verify` and `python -m unittest discover -s tests` before publishing.

[Build guide](CATALOGUE_BUILD.md) · [Shared rollout runbook](https://github.com/oomlout/oomlout_oobb_version_5/blob/main/AGENTS_ROLLOUT.md)

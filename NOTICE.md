# Notice

## Source

This template is a modified copy of [KDT_Hierarchical_KiBot](https://github.com/nguyen-v/KDT_Hierarchical_KiBot), commit `82d3b1f9322f49aca06d1253b06b714fab182b64` (16 October 2026).

Copyright (c) 2025 Nguyen Vincent. MIT License, kept unchanged in [LICENSE](LICENSE). Contributors: Kiara Navarro, Théo Heng.

Every file comes from that project except those listed as new below. Changes are offered under the same MIT License.

## Fonts

`kibot_resources/fonts` holds Liberation Sans and Liberation Serif, unmodified, from the Ubuntu `fonts-liberation` package. Digitized data copyright (c) 2010 Google Corporation; copyright (c) 2012 Red Hat, Inc. SIL Open Font License 1.1, see [the license](kibot_resources/fonts/LICENSE-Liberation-OFL.txt).

## Unknown origin

`Altium_Theme.json` and the design rules file headed "PCBWay Custom DRC for Kicad 8" came with the original project under its MIT License. It does not say whether they were adapted from elsewhere. Altium and PCBWay are trademarks of their owners, who are not connected with this template.

## Changes

- Renamed the project, drawing sheets and links. New icon and template description.
- Replaced the Arial and Times New Roman font files, which the MIT License does not cover, with Liberation Sans and Liberation Serif. Removed the stored letter outlines from the board file.
- `kibot_launch.sh`: no longer uses `eval`, checks its arguments, reports failures, keeps the web server on this computer, and only stops its own server.
- Docker scripts: share only the project folder, not the home folder or the password file `/etc/shadow`, and publish port 8000 to this computer only.
- `ci.yaml`: actions locked to exact commits, no forced push to `main`, releases made with GitHub's own tool, and tagged releases now build all outputs when the variant is `DRAFT`. Skips itself in the template's own repository.
- Added KiCad 10 support, now the default in `ci.yaml` and the Docker scripts. New `fix_sheet_uuid.py` works around a missing ID in KiCad 10 project files.
- Renamed the text variable `VARIANT` to `KIBOT_VARIANT`, because KiCad 10 uses the first name itself. 3D renders no longer use ray tracing.
- `get_changelog.py`: finds the `[Unreleased]` section.
- Fixed wrong paths in the README template and two KiBot files.
- New: `README.md`, `docs/`, `tests/`, `.github/workflows/checks.yaml`, `.gitattributes`, `meta/icon.png`, `meta/info.html`, this file.

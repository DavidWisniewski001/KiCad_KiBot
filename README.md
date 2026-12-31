# KiCad KiBot Template

A KiCad 8/9/10 project template that makes its own paperwork. You draw the schematic and board; [KiBot](https://github.com/INTI-CMNB/KiBot) produces the schematic PDF, fabrication and assembly drawings, Gerbers, drill files, BoM, 3D renders and ERC/DRC reports, on your computer or in GitHub Actions.

![Cover page of the generated schematic PDF](docs/schematic-cover.png)

> [!NOTE]
> In a project made from this template, KiBot replaces this file with a README about your board. The [guide](docs/GUIDE.md) stays.

## Install

1. Clone the template into your KiCad templates folder. For KiCad 8 or 9, use `8.0` or `9.0` instead of `10.0`, and set `kicad_version` in `.github/workflows/ci.yaml` to match.

   Windows (the folder may need an administrator prompt):

   ```
   cd "C:\Program Files\KiCad\10.0\share\kicad\template"
   git clone https://github.com/DavidWisniewski001/KiCad_KiBot.git
   ```

   Linux:

   ```
   mkdir -p ~/.local/share/kicad/10.0/template && cd ~/.local/share/kicad/10.0/template
   git clone https://github.com/DavidWisniewski001/KiCad_KiBot.git
   ```

2. Install the fonts in `kibot_resources/fonts`. On Windows, select the `.ttf` files, right-click and choose Install. On Linux:

   ```
   mkdir -p ~/.fonts && cp -i KiCad_KiBot/kibot_resources/fonts/*.ttf ~/.fonts/ && fc-cache
   ```

3. Copy the color theme `kibot_resources/colors/Altium_Theme.json` to your KiCad colors folder: `%APPDATA%\kicad\10.0\colors\` on Windows, `~/.config/kicad/10.0/colors/` on Linux.

4. In KiCad choose **File → New Project From Template** and pick **KiCad KiBot Template**. On Linux, KiCad does not copy the `.github` folder, so copy it into the new project yourself.

## Commands

Run these in your project folder, inside the KiBot container. The [guide](docs/GUIDE.md#running-locally) shows how to open it.

| Command | What it does | Files it changes |
| --- | --- | --- |
| `./kibot_launch.sh -v DRAFT` | Schematic PDF, netlist, BoM | Output folders, `README.md`, and text variables in the project file |
| `./kibot_launch.sh` | Everything, with ERC and DRC | Same as above, plus the stackup drawing in the board file |
| `./kibot_launch.sh --costs` | Cost spreadsheet | `Manufacturing/Assembly` |
| `./kibot_launch.sh --server` | Shows the results at `http://localhost:8000` | None |
| `./kibot_launch.sh --stop-server` | Stops that page | None |

The full run needs a board outline and at least one drilled hole. Use `DRAFT` until then.

## Settings

- `kibot_yaml/kibot_main.yaml`, under "Metadata" near the end: project, board, company and designer names, logo and repository address.
- `kibot_resources/templates`: fabrication notes, assembly notes, impedance table. These are examples. Check every note against your own requirements before sending a board out.
- `KiCad_KiBot.kicad_dru`: design rules, set for low-cost PCBWay 6-layer boards with 2 oz outer and 1 oz inner copper. Check them against your own fabricator.
- `.github/workflows/ci.yaml`: `kibot_variant` and `kicad_version`.

## Security and privacy

- The template sends no data of its own. KiBot may download 3D models and helper tools, and `--costs` sends part numbers to the distributors you set up.
- Your API keys go in `kibot_yaml/kicost_config_local.yaml`, which git ignores. Never commit it.
- The container sees only the project folder. The result page is reachable from your computer only.
- In GitHub Actions, `ci.yaml` can write to your repository: it commits the generated files and creates releases. The actions it uses are locked to exact versions, but the KiBot actions still download container images that their authors update.

## Update and remove

Update with `git pull` in the template folder. Existing projects are not changed. To remove the template, delete its folder.

## Credits and license

Based on [KDT_Hierarchical_KiBot](https://github.com/nguyen-v/KDT_Hierarchical_KiBot) by Nguyen Vincent, with contributions from Kiara Navarro and Théo Heng. The original has a [video tutorial](https://www.youtube.com/watch?v=63R6Wnx44uY). The work is done by [KiBot](https://github.com/INTI-CMNB/KiBot) and [KiCad](https://www.kicad.org/).

MIT License, see [LICENSE](LICENSE). The fonts are under the SIL Open Font License. [NOTICE.md](NOTICE.md) lists sources and changes.

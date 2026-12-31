#!/bin/bash
# Runs KiBot with the options that match the chosen variant.

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

variant="CHECKED"
revision=""
costs_flag=false
server_action=""
server_port=8000
pid_file=".kibot_server.pid"
config="kibot_yaml/kibot_main.yaml"
costs_config="kibot_yaml/kicost_config_local.yaml"

function warn() { echo -e "${YELLOW}$1${NC}" >&2; }
function info() { echo -e "${GREEN}$1${NC}"; }

function display_help() {
    cat <<'HELP'
USAGE
  ./kibot_launch.sh [OPTIONS]

OPTIONS
  -v, --variant VARIANT   DRAFT, PRELIMINARY, CHECKED (default), RELEASED, or your own name.
  --version VERSION       Revision printed on the documents. Default: read from CHANGELOG.md.
  --costs                 Only make the XLSX cost spreadsheet. Needs your distributor API keys.
  --server [PORT]         Serve this folder as a web page (default port: 8000).
  --stop-server           Stop that web server.
  -h, --help              Show this help.

VARIANTS
  DRAFT        Schematic only: schematic PDF, netlist and BoM.
  PRELIMINARY  Schematic and PCB documents, without ERC/DRC.
  CHECKED      Schematic and PCB documents, with ERC/DRC.
  RELEASED     Same as CHECKED. For releases.
  Other names  Same as CHECKED, saved in the Variants folder.
HELP
}

function need_value() {
    if [[ -z "$2" || "$2" == -* ]]; then
        warn "$1 requires a value."
        exit 1
    fi
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --variant|-v)
            need_value "$1" "$2"
            variant="$2"
            shift
            ;;
        --version)
            need_value "$1" "$2"
            revision="$2"
            shift
            ;;
        --costs)
            costs_flag=true
            ;;
        --server)
            server_action="start"
            if [[ -n "$2" && "$2" != -* ]]; then
                server_port="$2"
                shift
            fi
            ;;
        --stop-server)
            server_action="stop"
            ;;
        -h|--help)
            display_help
            exit 0
            ;;
        *)
            warn "Unrecognized argument: $1"
            display_help
            exit 1
            ;;
    esac
    shift
done

if [[ ! "$variant" =~ ^[A-Za-z0-9_-]+$ ]]; then
    warn "Variant names can only use letters, digits, '_' and '-'."
    exit 1
fi

# All paths below are relative to the project folder
cd "$(dirname "${BASH_SOURCE[0]}")" || exit 1

# Prints the PID of our own web server, if it is running
function running_server() {
    local pid args
    [[ -f "$pid_file" ]] || return 1
    pid=$(<"$pid_file")
    [[ "$pid" =~ ^[0-9]+$ ]] || return 1
    # Check the program behind the number, so an old PID file never stops something else
    args=$(ps -p "$pid" -o args= 2>/dev/null || tr '\0' ' ' 2>/dev/null < "/proc/$pid/cmdline")
    [[ "$args" == *http.server* ]] || return 1
    echo "$pid"
}

if [[ "$server_action" == "stop" ]]; then
    if pid=$(running_server); then
        kill "$pid"
        rm -f "$pid_file"
        info "Server stopped."
        exit 0
    fi
    rm -f "$pid_file"
    warn "No server is running."
    exit 1
fi

if [[ "$server_action" == "start" ]]; then
    if [[ ! "$server_port" =~ ^[0-9]+$ ]]; then
        warn "The port must be a number."
        exit 1
    fi
    if pid=$(running_server); then
        warn "A server is already running (PID $pid). Stop it first with --stop-server."
        exit 1
    fi
    # The project folder can hold private files, so only this computer may connect.
    # Inside Docker the server has to listen on every address to be reachable; the
    # docker_kibot scripts then publish the port to this computer only.
    bind="127.0.0.1"
    [[ -f /.dockerenv ]] && bind="0.0.0.0"
    python3 -m http.server "$server_port" --bind "$bind" &
    pid=$!
    sleep 1
    if ! kill -0 "$pid" 2>/dev/null; then
        warn "The server could not start on port $server_port."
        exit 1
    fi
    echo "$pid" > "$pid_file"
    info "Server running. Open http://localhost:$server_port"
    exit 0
fi

if [[ -z "$revision" ]]; then
    revision=$(python3 kibot_resources/scripts/get_changelog_version.py -f CHANGELOG.md)
fi

python3 kibot_resources/scripts/fix_sheet_uuid.py || exit 1

# ODB++ output needs KiCad 9 or later
kicad_major=$(kicad-cli --version 2>/dev/null | cut -d. -f1)
all_group="all_group"
if [[ "$kicad_major" =~ ^[0-9]+$ && "$kicad_major" -ge 9 ]]; then
    all_group="all_group_k9"
fi

case "$variant" in
    DRAFT|PRELIMINARY|CHECKED|RELEASED) output_dir="." ;;
    *) output_dir="Variants" ;;
esac

status=0
# run_kibot PREFLIGHTS_TO_SKIP TARGET [EXTRA_OPTIONS...]
function run_kibot() {
    local skip="$1" target="$2"
    shift 2
    local cmd=(kibot)
    [[ -n "$skip" ]] && cmd+=(--skip-pre "$skip")
    cmd+=(-c "$config" -d "$output_dir" -g "variant=$variant" -E "REVISION=$revision" "$@" "$target")
    info "Running: ${cmd[*]}"
    "${cmd[@]}" || status=$?
}

if [[ "$costs_flag" == true ]]; then
    if [[ ! -f "$costs_config" ]]; then
        warn "Missing $costs_config. Copy kibot_yaml/kicost_config_local_template.yaml to that name and add your API keys."
        exit 1
    fi
    run_kibot erc,drc,draw_fancy_stackup xlsx_bom -E "KICOST_CONFIG=$costs_config"
else
    # The first run makes the files that the second run places on the drawings
    case "$variant" in
        DRAFT)
            run_kibot set_text_variables,draw_fancy_stackup,erc,drc md_readme
            run_kibot draw_fancy_stackup,erc,drc draft_group
            ;;
        PRELIMINARY)
            run_kibot erc,drc notes
            run_kibot erc,drc "$all_group"
            ;;
        *)
            run_kibot set_text_variables,draw_fancy_stackup,erc,drc notes
            run_kibot "" "$all_group"
            ;;
    esac
fi

exit "$status"

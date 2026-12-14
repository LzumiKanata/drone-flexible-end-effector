set -e
py=~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3
"$py" work/revise_final/data.py
FONTCONFIG_FILE="$PWD/work/optimization/fonts/fonts.conf" soffice "-env:UserInstallation=file://$(mktemp -d /private/tmp/qdata.XXXXXX)" --headless --convert-to pdf --outdir work/revise_final/figures work/revise_final/figures/数值图表_可编辑.xlsx
"$py" work/v2_paper_figures/crop.py work/revise_final/figures

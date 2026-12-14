set -e
py=~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3
"$py" work/route_page/resize.py "$@"
FONTCONFIG_FILE="$PWD/work/optimization/fonts/fonts.conf" soffice "-env:UserInstallation=file://$(mktemp -d /private/tmp/qroute.XXXXXX)" --headless --convert-to pdf --outdir work/route_page/render 'outputs/申报书_总体路线整页版_2026-12-13/创新项目申报表_40页总体路线整页版.docx'
python3 work/route_page/metrics.py

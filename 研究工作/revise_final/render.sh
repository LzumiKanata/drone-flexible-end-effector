set -e
py=~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3
"$py" work/revise_final/insert.py "$@"
FONTCONFIG_FILE="$PWD/work/optimization/fonts/fonts.conf" soffice "-env:UserInstallation=file://$(mktemp -d /private/tmp/qff.XXXXXX)" --headless --convert-to pdf --outdir work/revise_final/render 'outputs/申报书_图表与版面修订_2026-12-13/创新项目申报表_40页图表修订版.docx'
"$py" work/revise_final/check.py
"$py" work/revise_final/contact.py

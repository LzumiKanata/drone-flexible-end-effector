set -e
py=~/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3
"$py" work/noimage40/expand.py
FONTCONFIG_FILE="$PWD/work/optimization/fonts/fonts.conf" soffice "-env:UserInstallation=file://$(mktemp -d /private/tmp/qforty.XXXXXX)" --headless --convert-to pdf --outdir work/noimage40/render 'outputs/无图片版_40页研究整合版_2026-12-13/创新项目申报表_40页研究整合版.docx'
"$py" work/noimage40/check.py
"$py" work/noimage40/contact.py

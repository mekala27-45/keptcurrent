#!/usr/bin/env bash
# Install every pinned scanner into scan/tools. Each one is checked on the way in:
#   Go scanners     built from go.mod and go.sum, verified against sum.golang.org
#   semgrep, bandit installed with --require-hashes from requirements.txt
#   SpotBugs        fetched from Maven Central with strict checksums (-C)
#   PSScriptAnalyzer installed from the PowerShell Gallery at an exact version
set -euo pipefail
here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$here/bin"
export GOFLAGS=-mod=readonly GOTOOLCHAIN=auto
for spec in "osv-scanner github.com/google/osv-scanner/v2/cmd/osv-scanner" \
            "gitleaks github.com/zricethezav/gitleaks/v8" \
            "grype github.com/anchore/grype/cmd/grype" \
            "syft github.com/anchore/syft/cmd/syft"; do
  set -- $spec
  (cd "$here/go/$1" && go mod verify >/dev/null && go build -trimpath -o "$here/bin/$1" "$2")
  echo "built $1"
done
uv venv -q -p 3.12 "$here/.venv"
uv pip install -q -p "$here/.venv" --require-hashes -r "$here/python/requirements.txt"
(cd "$here/spotbugs" && mvn -B -C -q org.apache.maven.plugins:maven-dependency-plugin:3.11.0:copy-dependencies -DoutputDirectory=lib)
pwsh -NoProfile -Command "if (-not (Get-Module -ListAvailable PSScriptAnalyzer | Where-Object Version -eq '1.25.0')) { Install-Module PSScriptAnalyzer -RequiredVersion 1.25.0 -Force -Scope CurrentUser }"
echo "scanners installed"

#!/usr/bin/env bash
# Run inside the target Fedora container; never substitute a host Python ABI.
set -euo pipefail
cd "$(dirname "$0")/.."
fedora=$(rpm -E '%{fedora}')
case "$fedora" in 44|45|46) ;; *) echo "Unsupported Fedora: $fedora" >&2; exit 1 ;; esac
version=$(python3 -c 'import tomllib; print(tomllib.load(open("pyproject.toml", "rb"))["project"]["version"])')
top=$(mktemp -d)
trap 'rm -rf "$top"' EXIT
mkdir -p "$top"/{BUILD,BUILDROOT,RPMS,SOURCES,SPECS,SRPMS}
git -c safe.directory="$PWD" archive --format=tar --prefix="svlang-$version/" HEAD | gzip -n > "$top/SOURCES/svlang-$version.tar.gz"
python3 -m pip download --no-deps --no-binary=:all: --no-build-isolation \
    --dest "$top/SOURCES" 'fluent.syntax==0.19.0'
rpmbuild -ba --define "_topdir $top" packaging/python3-fluent-syntax.spec
dnf install -y "$top"/RPMS/noarch/python3-fluent-syntax-*.rpm
rpmbuild -ba --define "_topdir $top" --define "svlang_version $version" packaging/svlang.spec
# A successful build alone does not prove that the target can install the result.
dnf install -y "$top"/RPMS/noarch/svlang-*.rpm
svlang --help
python3 -c 'import svlang; from fluent.syntax import FluentParser; FluentParser().parse("hello = Hej")'
abi=$(python3 -c 'import sys; print(f"{sys.version_info.major}.{sys.version_info.minor}")')
for package in "$top"/RPMS/noarch/*.rpm; do
    rpm -qp --requires "$package" | grep -Fx "python(abi) = $abi"
    [[ $(rpm -qp --qf '%{RELEASE}' "$package") == *.fc"$fedora" ]]
done
mkdir -p "dist/fedora/$fedora"
cp "$top"/RPMS/noarch/*.rpm "$top"/SRPMS/*.rpm "dist/fedora/$fedora/"

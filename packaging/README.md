# Fedora RPMs

The RPM workflow builds Fedora 44, 45 and 46 independently. Each container uses
its default Python, so RPM generates the correct `python(abi)` dependency and
Python installation paths. Do not override that dependency or relabel an RPM
built on a different Fedora release.

For a local build, check out the desired commit and run from the repository root:

```sh
podman run --rm -v "$PWD:/work:Z" -w /work registry.fedoraproject.org/fedora:45 \
  bash -c 'dnf install -y git tar gzip rpm-build python3-devel pyproject-rpm-macros python3-pip python3-setuptools python3-setuptools_scm python3-wheel python3-typing-extensions && git config --global --add safe.directory /work && bash packaging/build-fedora.sh'
```

The builder archives the checked-out Git HEAD. Commit source changes before
building them. Output is written to `dist/fedora/<release>/`. It builds the Fluent
syntax dependency for the same target, installs both packages with DNF, runs CLI
and import checks, and verifies the generated ABI requirement and Fedora suffix.
The Fedora 46 image and repositories must be available to build that target.

On published GitHub releases, the workflow uploads binary and source RPMs only
after all three targets succeed. The rpm-repo importer discovers the binary RPMs
from the latest release and publishes separate `fedora/$releasever` indexes.

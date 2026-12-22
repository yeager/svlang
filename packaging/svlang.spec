Name:           svlang
Version:        %{svlang_version}
Release:        4%{?dist}
Summary:        Swedish language checks for translators
License:        MIT
URL:            https://github.com/yeager/svlang
Source0:        svlang-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  pyproject-rpm-macros
BuildRequires:  python3-setuptools
BuildRequires:  python3dist(setuptools-scm)
BuildRequires:  python3-wheel
Requires:       python3-fluent-syntax >= 0.19
Recommends:     python3-polib
Recommends:     hunspell-sv

%description
Swedish spelling, terminology, consistency and readability checks.

%prep
%autosetup

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files svlang
install -Dpm644 data/man/svlang.1 %{buildroot}%{_mandir}/man1/svlang.1

%check
%pyproject_check_import

%files -f %{pyproject_files}
%license LICENSE
%doc README.md
%{_bindir}/svlang
%{_mandir}/man1/svlang.1*

Name:           python3-fluent-syntax
Version:        0.19.0
Release:        2%{?dist}
Summary:        Fluent localization syntax parser
License:        Apache-2.0
URL:            https://github.com/projectfluent/python-fluent
Source0:        fluent.syntax-%{version}.tar.gz
BuildArch:      noarch
BuildRequires:  python3-devel
BuildRequires:  pyproject-rpm-macros
BuildRequires:  python3-setuptools
BuildRequires:  python3-wheel
BuildRequires:  python3-typing-extensions

%description
Parser, serializer and syntax tree for Fluent localization resources.

%prep
%autosetup -n fluent.syntax-%{version}

%build
%pyproject_wheel

%install
%pyproject_install
%pyproject_save_files fluent

%check
%pyproject_check_import

%files -f %{pyproject_files}

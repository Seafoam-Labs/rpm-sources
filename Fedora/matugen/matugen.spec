# Needed by pearl: its theme generator only accepts "matugen 4.x".
# Fedora ships 3.1.0 (source package rust-matugen); this standalone, vendored
# build replaces the "matugen" binary package through its higher version.
#
# Source1 is created with ./matugen-vendor.sh %%{version}
%define _disable_source_fetch 0

Name:           matugen
Version:        4.2.0
Release:        1%{?dist}
Summary:        Material You and base16 color generation tool with templates

# matugen itself is GPL-2.0-or-later. The vendored crates are statically
# linked: take the complete expression from the %%cargo_license_summary output
# of the first build log and extend this tag accordingly.
License:        GPL-2.0-or-later
URL:            https://github.com/InioX/matugen
Source0:        %{url}/archive/v%{version}/matugen-%{version}.tar.gz
Source1:        matugen-%{version}-vendor.tar.xz

BuildRequires:  cargo-rpm-macros >= 26

%description
Matugen generates a Material You or base16 color scheme from an image or a
color and renders it through user-provided templates.


%prep
%autosetup -n matugen-%{version} -a1
%cargo_prep -v vendor


%build
%cargo_build
%{cargo_license_summary}
%{cargo_license} > LICENSE.dependencies
%{cargo_vendor_manifest}


%install
install -Dpm0755 target/rpm/matugen %{buildroot}%{_bindir}/matugen


%check
%{buildroot}%{_bindir}/matugen --version | grep -F 'matugen %{version}'


%files
%license LICENSE
%license LICENSE.dependencies
%license cargo-vendor.txt
%doc README.md CHANGELOG.md
%{_bindir}/matugen


%changelog
* Fri Nov 27 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 4.2.0-1
- Initial vendored package for the seafoam-labs repository

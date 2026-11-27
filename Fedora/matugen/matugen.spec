# Needed by pearl: its theme generator only accepts "matugen 4.x".
# Fedora ships 3.1.0 (source package rust-matugen); this standalone, vendored
# build replaces the "matugen" binary package through its higher version.
#
# Default: the crates are vendored during %%prep, pinned by upstream's
# Cargo.lock. This needs network access in the build root (COPR project
# settings: "Enable internet access during builds") and no extra source file.
#
# "--without online_vendor": offline build from a prepared tarball
# (./matugen-vendor.sh %%{version}) placed next to the spec as Source1.
%bcond online_vendor 1
%define _disable_source_fetch 0

# Some vendored crates ship executable .rs files starting with "#![...]";
# once copied into the debugsource tree they look like broken shebangs.
%global __brp_mangle_shebangs_exclude_from ^/usr/src/debug/.*$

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
%if %{without online_vendor}
Source1:        matugen-%{version}-vendor.tar.xz
%endif

BuildRequires:  cargo-rpm-macros >= 26
BuildRequires:  cargo

%description
Matugen generates a Material You or base16 color scheme from an image or a
color and renders it through user-provided templates.


%prep
%if %{with online_vendor}
%autosetup -n matugen-%{version}
# Must run before %%cargo_prep, which switches cargo to offline mode.
cargo vendor --locked vendor >/dev/null
%else
%autosetup -n matugen-%{version} -a1
%endif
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

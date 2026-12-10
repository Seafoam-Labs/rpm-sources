# Fedora port of the Devario "libpearl" PKGBUILD (packaging/Devario/libpearl).
# Required by pearl >= 1.1.0: the shared libpearl-1 core at run time and the
# Zig source tree (libpearl-devel) at build time. Builds fully offline.

# libpearl needs exactly Zig 0.17.1, Fedora ships 0.16.0. The upstream
# toolchain tarball is used at build time only. "--without bundled_zig" uses a
# packaged zig 0.17.1 instead.
%bcond bundled_zig 1
%bcond check 1

%global zig_ver         0.17.1
%global arocc_rev       630d99ed60fe61ccabe721f1af60881f8b2adde3
%global gobject_ver     0.11.0-zig-0.17.0-2026-10-02-38-1

%global zig_dir         %{_builddir}/zig-x86_64-linux-%{zig_ver}
%global zig_pkgs        %{_builddir}/zig-packages
%global zig_cache       %{_builddir}/zig-global-cache
# Where Pearl's recipe expects the source tree (LIBPEARL_PREFIX default).
%global zig_srcdir      %{_datadir}/zig/libpearl

# Same policy as the pearl package: no debuginfo, binaries left as built.
%global debug_package %{nil}
%global __brp_strip %{nil}
%global __brp_strip_comment_note %{nil}
%global __brp_strip_static_archive %{nil}
%undefine _auto_set_build_flags
# The shipped Zig source tree is build input for other packages, not
# something to scan for shebangs or run-time dependencies.
%global __brp_mangle_shebangs_exclude_from ^%{zig_srcdir}/.*$
%global __requires_exclude_from ^%{zig_srcdir}/.*$

Name:           libpearl
Version:        0.1.1
Release:        3%{?dist}
Summary:        Zig + GTK4 presentation library, theme engine and i18n primitives from Pearl

License:        GPL-3.0-only
URL:            https://github.com/Seafoam-Labs/libpearl
Source0:        %{url}/archive/v%{version}/libpearl-%{version}.tar.gz
# Build-time toolchain.
Source4:        https://ziglang.org/download/%{zig_ver}/zig-x86_64-linux-%{zig_ver}.tar.xz
# Zig packages from build.zig.zon; aro is a dependency of translate-c.
Source10:       https://codeberg.org/ziglang/translate-c/archive/2.0.2.tar.gz#/zig-translate-c-2.0.2.tar.gz
Source11:       https://codeberg.org/ziglang/arocc/archive/%{arocc_rev}.tar.gz#/zig-arocc-%{arocc_rev}.tar.gz
Source13:       https://github.com/ghostty-org/zig-gobject/releases/download/%{gobject_ver}/ghostty-gobject-%{gobject_ver}.tar.gz

# PKGBUILD: arch=('x86_64')
ExclusiveArch:  x86_64

%if %{without bundled_zig}
BuildRequires:  (zig >= %{zig_ver} with zig < 0.18)
%endif
BuildRequires:  gcc
BuildRequires:  pkgconf-pkg-config
BuildRequires:  tar
BuildRequires:  xz
BuildRequires:  pkgconfig(gtk4)
BuildRequires:  pkgconfig(glib-2.0)
BuildRequires:  pkgconfig(gio-2.0)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libarchive)
BuildRequires:  pkgconfig(libcurl)
%if %{with check}
# scripts/abi-check.py runs "nm -D" on the built core.
BuildRequires:  python3
BuildRequires:  binutils
# The theme-engine tests render real templates by spawning "matugen" and
# accept only a 4.x version string (PKGBUILD: makedepends matugen).
BuildRequires:  (matugen >= 4 with matugen < 5)
%endif

Requires:       hicolor-icon-theme

%description
libpearl is the presentation library for Pearl and Pearl-style GTK 4
applications: component widgets, the scoped Material stylesheet, the symbolic
icon set, a style manager and the read-only appearance contract.

This package contains the shared libpearl-1 core, its installed stylesheet
and icons, and the standalone demo application.


%package devel
Summary:        Zig source tree and link library for building against libpearl
Requires:       %{name}%{?_isa} = %{version}-%{release}

%description devel
The libpearl, pearl-themes and libpearl-i18n Zig sources, installed in
%{zig_srcdir} for consumers that use them as path dependencies (Pearl's
build links ../libpearl to this directory), and the unversioned libpearl-1
link library used with -Dsystem-core=true.


%prep
%autosetup -n libpearl-%{version}
%if %{with bundled_zig}
tar -xf %{SOURCE4} -C %{_builddir}
%endif

# A flat directory of unpacked Zig packages named by the hash pinned in
# build.zig.zon; ZIG_LOCAL_PKG_DIR points "zig build" at it, nothing is fetched.
zig_pkg() {
    mkdir -p "%{zig_pkgs}/$1"
    tar -xf "$2" --strip-components=1 -C "%{zig_pkgs}/$1"
}
zig_pkg translate_c-2.0.2-Q_BUWvBNBwBgPKQJPblip6M7AHNK_IPNPmyv4rSIQMQc     %{SOURCE10}
zig_pkg aro-0.0.0-JSD1QvCRNwC2O1Jkop9TO6sXb1U1vhrH8FnYK1VdEMKn             %{SOURCE11}
zig_pkg gobject-0.3.2-Skun7LuIogBbEh-6WrLeEzMaRCnOMB3eOf__RaPYSMCZ         %{SOURCE13}

# The source tree shipped in libpearl-devel must be pristine: take the copy
# now, before any build or test writes caches into it (same file list as the
# PKGBUILD).
mkdir -p %{_builddir}/libpearl-zig-src
cp -a build.zig build.zig.zon .zigversion LICENSE README.md src resources themes \
    i18n abi scripts docs bindings tests %{_builddir}/libpearl-zig-src/


%build
%if %{with bundled_zig}
export PATH="%{zig_dir}:$PATH"
%endif
test "$(zig version)" = %{zig_ver}
export ZIG_GLOBAL_CACHE_DIR=%{zig_cache}
export ZIG_LOCAL_PKG_DIR=%{zig_pkgs}
# The PKGBUILD passes no -Dcpu, which targets the build machine's own CPU.
# A distributed library must not depend on the builder: use the baseline,
# like the pearl package does.
zig build -Doptimize=safe -Dcpu=baseline


%install
%if %{with bundled_zig}
export PATH="%{zig_dir}:$PATH"
%endif
export ZIG_GLOBAL_CACHE_DIR=%{zig_cache}
export ZIG_LOCAL_PKG_DIR=%{zig_pkgs}
# Core library, demo binary, desktop entry, metainfo, icon, stylesheet.
zig build install --prefix %{buildroot}%{_prefix} -Doptimize=safe -Dcpu=baseline
# Zig installs libraries into <prefix>/lib; Fedora's loader path is %%{_libdir}.
if [ "%{_libdir}" != "%{_prefix}/lib" ]; then
    install -d %{buildroot}%{_libdir}
    mv %{buildroot}%{_prefix}/lib/libpearl-1.so* %{buildroot}%{_libdir}/
    rmdir %{buildroot}%{_prefix}/lib 2>/dev/null || :
fi
# Only the shared core is packaged; the static dev archive is not installed
# by upstream, but make sure nothing else slipped in.
test -e %{buildroot}%{_libdir}/libpearl-1.so

# Source tree for Zig consumers (path dependencies against the prefix).
install -d %{buildroot}%{zig_srcdir}
cp -a %{_builddir}/libpearl-zig-src/. %{buildroot}%{zig_srcdir}/


%check
%if %{with check}
%if %{with bundled_zig}
export PATH="%{zig_dir}:$PATH"
%endif
export ZIG_GLOBAL_CACHE_DIR=%{zig_cache}
export ZIG_LOCAL_PKG_DIR=%{zig_pkgs}
zig build test -Doptimize=safe -Dcpu=baseline
(cd i18n && zig build test -Doptimize=safe -Dcpu=baseline)
%endif


%files
%license LICENSE
%doc README.md RELEASE_NOTES.md
%{_bindir}/libpearl-demo
%{_libdir}/libpearl-1.so.0*
%{_datadir}/libpearl/
%{_datadir}/applications/org.libpearl.Demo.desktop
%{_metainfodir}/org.libpearl.Demo.metainfo.xml
%{_datadir}/icons/hicolor/scalable/apps/org.libpearl.Demo.svg

%files devel
%{_libdir}/libpearl-1.so
%dir %{_datadir}/zig
%{zig_srcdir}/


%changelog
* Thu Dec 10 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 0.1.1-1
- Initial package for the seafoam-labs repository (needed by pearl 1.1.0)

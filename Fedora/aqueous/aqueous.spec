# Fedora port of the Devario "aqueous" PKGBUILD (compositor only).
# Targets: Fedora 43 / 44 / 45 / rawhide. Builds fully offline (mock/COPR
# without network): every Zig dependency and the pinned wlroots are SourceN.

# x86-64-v3 like the PKGBUILD. Use "--without x86_64_v3" for Fedora's baseline.
%bcond x86_64_v3 1
# Upstream's wlroots script hard-requires wayland-protocols >= 1.49. They are
# build-time-only XML files, so a private copy is used instead of depending on
# what a given Fedora release happens to ship. "--without" uses the system one.
%bcond bundled_wayland_protocols 1
%bcond check 1

%define _disable_source_fetch 0
%global wlroots_ver     0.20.2
%global wp_ver          1.49
%global translate_c_rev 57c559cf581b1fcad90494eda219f98abeb155ce
%global arocc_rev       5f5a050569a95ecc40a426f0c3666ae7ef987ede

%global zig_cache       %{_builddir}/zig-global-cache
%global wlr_prefix      %{_builddir}/Aqueous-%{version}/compositor/.deps/wlroots-render-hook
%global wp_prefix       %{_builddir}/wayland-protocols-prefix
%global aq_dist         %{_builddir}/aqueous-dist

# PKGBUILD: options=('!strip' '!debug'). The patched wlroots intentionally
# keeps its symbols and assertions for diagnostics.
%global debug_package %{nil}
%global __brp_strip %{nil}
%global __brp_strip_comment_note %{nil}
%global __brp_strip_static_archive %{nil}

# The private, patched libwlroots must neither satisfy nor pull in the
# distribution's wlroots.
%global __provides_exclude_from ^%{_libdir}/aqueous/.*$
%global __requires_exclude ^libwlroots-0\\.20\\.so.*$

Name:           aqueous
Version:        1.0.11
Release:        5%{?dist}
Summary:        Aqueous Wayland compositor (stable, compositor only)

License:        GPL-3.0-only AND MIT AND 0BSD AND CC-BY-SA-4.0
URL:            https://github.com/Seafoam-Labs/Aqueous
Source0:        %{url}/archive/v%{version}/Aqueous-%{version}.tar.gz
# Pinned and patched by compositor/scripts/build-wlroots-render-hook.sh,
# which also verifies the archive's sha256.
Source1:        https://gitlab.freedesktop.org/wlroots/wlroots/-/archive/%{wlroots_ver}/wlroots-%{wlroots_ver}.tar.gz
Source2:        https://gitlab.freedesktop.org/wayland/wayland-protocols/-/releases/%{wp_ver}/downloads/wayland-protocols-%{wp_ver}.tar.xz
# Zig packages from compositor/build.zig.zon (same set as nix/zig-deps.nix).
Source10:       https://codeberg.org/ifreund/zig-pixman/archive/v0.3.0.tar.gz#/zig-pixman-0.3.0.tar.gz
Source11:       https://codeberg.org/ifreund/zig-wayland/archive/v0.6.0.tar.gz#/zig-wayland-0.6.0.tar.gz
Source12:       https://codeberg.org/ifreund/zig-wlroots/archive/v0.20.1.tar.gz#/zig-wlroots-0.20.1.tar.gz
Source13:       https://codeberg.org/ifreund/zig-xkbcommon/archive/v0.4.0.tar.gz#/zig-xkbcommon-0.4.0.tar.gz
Source14:       https://codeberg.org/ziglang/translate-c/archive/%{translate_c_rev}.tar.gz#/zig-translate-c-%{translate_c_rev}.tar.gz
Source15:       https://github.com/Vexu/arocc/archive/%{arocc_rev}/arocc-%{arocc_rev}.tar.gz

# PKGBUILD: arch=('x86_64' 'aarch64')
ExclusiveArch:  x86_64 aarch64

BuildRequires:  (zig >= 0.16.0 with zig < 0.17)
BuildRequires:  gcc
BuildRequires:  clang
BuildRequires:  lld
BuildRequires:  llvm
BuildRequires:  meson
BuildRequires:  ninja-build
BuildRequires:  pkgconf-pkg-config
BuildRequires:  patch
BuildRequires:  patchelf
BuildRequires:  binutils
# Upstream's wlroots probes are built with -fsanitize=address,undefined.
BuildRequires:  libasan
BuildRequires:  libubsan
# Only probed with "command -v" by the wlroots script; nothing is downloaded.
BuildRequires:  curl
BuildRequires:  python3
BuildRequires:  scdoc
BuildRequires:  glslang
BuildRequires:  glslc
BuildRequires:  vulkan-headers
BuildRequires:  pkgconfig(hwdata)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  pkgconfig(wayland-client)
%if %{without bundled_wayland_protocols}
BuildRequires:  pkgconfig(wayland-protocols) >= 1.49
%endif
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(libinput)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(libevdev)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(libsystemd)
BuildRequires:  pkgconfig(libseat)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libdisplay-info)
BuildRequires:  pkgconfig(libliftoff)
BuildRequires:  pkgconfig(lcms2)
BuildRequires:  pkgconfig(vulkan)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xcb-errors)
BuildRequires:  pkgconfig(xcb-icccm)
BuildRequires:  pkgconfig(xcb-ewmh)
BuildRequires:  pkgconfig(xcb-renderutil)
BuildRequires:  pkgconfig(xwayland)

# Library dependencies (wayland, libinput, libseat, libliftoff, lcms2, xcb, ...)
# are generated from the ELF files. The ones below are not link-time visible.
Requires:       xorg-x11-server-Xwayland
Requires:       mesa-dri-drivers
# Also carries the Mesa Vulkan layers (Arch: vulkan-mesa-layers).
Requires:       mesa-vulkan-drivers
Requires:       pipewire
Requires:       libdecor
Requires:       brightnessctl
Requires:       playerctl

Provides:       bundled(wlroots) = %{wlroots_ver}

%description
Aqueous is a Wayland compositor built on a patched, privately installed
wlroots %{wlroots_ver} with a Vulkan render hook.

This is the minimal stable compositor for consumers such as pearl-greeter:
only the compositor binary, its private wlroots and the manual page are
shipped.


%prep
%autosetup -n Aqueous-%{version}

%if %{with bundled_wayland_protocols}
tar -xf %{SOURCE2} -C %{_builddir}
%endif

# Zig 0.16 unpacks into ./zig-pkg/<hash> and keeps a copy in the global cache,
# so the later "zig build" never touches the network.
cd compositor
for dep in %{SOURCE10} %{SOURCE11} %{SOURCE12} %{SOURCE13} %{SOURCE14} %{SOURCE15}; do
    zig fetch --global-cache-dir %{zig_cache} "$dep"
done
# Fail here, not half-way through the build, if an archive stopped matching
# the hash pinned in build.zig.zon.
for pkg in \
    pixman-0.3.0-LClMnz2VAAAs7QSCGwLimV5VUYx0JFnX5xWU6HwtMuDX \
    wayland-0.6.0-lQa1kqz8AQADQmdNJsNhLoNHcnEGEUjrOaPV-dtEnEmX \
    wlroots-0.20.1-jmOlcqNVBAB3uB5oqBTzpRlwu-FmMyyZMVAWCe5kmcSt \
    xkbcommon-0.4.0-VDqIe0i2AgDRsok2GpMFYJ8SVhQS10_PI2M_CnHXsJJZ \
    translate_c-0.0.0-Q_BUWlX1BgCD1wo6uo97prlp9VJ4gxAjwN_vZ7nsSjGN \
    aro-0.0.0-JSD1Qi7QNgDnfcrdEJf82v3o6MhZySjYVrtdfEf3E4Se; do
    test -d "zig-pkg/$pkg" || { echo "Zig package hash mismatch: $pkg" >&2; exit 1; }
done


%build
export ZIG_GLOBAL_CACHE_DIR=%{zig_cache}

%if %{with bundled_wayland_protocols}
meson setup %{_builddir}/wayland-protocols-build %{_builddir}/wayland-protocols-%{wp_ver} \
    --prefix=%{wp_prefix} -Dtests=false
meson install -C %{_builddir}/wayland-protocols-build
# wlroots-0.20.pc requires wayland-protocols, and upstream's script replaces
# PKG_CONFIG_PATH for its own probes, so extend pkg-config's base search
# directories, which survive that.
export PKG_CONFIG_LIBDIR="%{wp_prefix}/share/pkgconfig:%{_libdir}/pkgconfig:%{_datadir}/pkgconfig"
# wlroots includes <wayland-protocols/*-enum.h> but only asks pkg-config for
# the protocol data directory, so the private include directory has to be put
# on the compiler's search path (wlroots itself and the script's cc probes).
test -f %{wp_prefix}/include/wayland-protocols/xdg-shell-enum.h
export CPATH="%{wp_prefix}/include${CPATH:+:$CPATH}"
%endif

# x86-64-v3 is shared by supported Intel and AMD CPUs; ARM stays baseline.
zig_cpu=baseline
%ifarch x86_64
%if %{with x86_64_v3}
zig_cpu=x86_64_v3
export CFLAGS="${CFLAGS:+$CFLAGS }-march=x86-64-v3 -mtune=generic"
export CXXFLAGS="${CXXFLAGS:+$CXXFLAGS }-march=x86-64-v3 -mtune=generic"
%endif
%endif

cd compositor
# Finds wlroots-%{wlroots_ver}.tar.gz next to the other sources.
AQUEOUS_WLROOTS_CACHE_DIR="$(dirname %{SOURCE1})" \
    bash scripts/build-wlroots-render-hook.sh
%if %{with bundled_wayland_protocols}
# Same headers for the Zig side: reachable through the include directory that
# wlroots-0.20.pc already exports, whatever translate-c does with CPATH.
ln -s %{wp_prefix}/include/wayland-protocols \
    %{wlr_prefix}/include/wlroots-0.20/wayland-protocols
%endif
PKG_CONFIG_PATH="%{wlr_prefix}/lib/pkgconfig${PKG_CONFIG_PATH:+:$PKG_CONFIG_PATH}" \
    zig build -Dcpu="$zig_cpu" -Doptimize=ReleaseSafe -Dxwayland -Dllvm \
    -Dman-pages=true -Dversion-string=%{version} --prefix %{aq_dist}


%install
install -Dpm0755 %{aq_dist}/bin/aqueous %{buildroot}%{_bindir}/aqueous
install -Dpm0755 %{aq_dist}/lib/aqueous/libwlroots-0.20.so \
    %{buildroot}%{_libdir}/aqueous/libwlroots-0.20.so
# Upstream links with $ORIGIN/../lib/aqueous; follow Fedora's libdir instead.
patchelf --set-rpath '$ORIGIN/../%{_lib}/aqueous' %{buildroot}%{_bindir}/aqueous
test "$(patchelf --print-rpath %{buildroot}%{_bindir}/aqueous)" = '$ORIGIN/../%{_lib}/aqueous'
install -Dpm0644 %{aq_dist}/share/man/man1/aqueous.1 %{buildroot}%{_mandir}/man1/aqueous.1
# check-rpaths: a $ORIGIN-relative path containing ".." is intended here.
export QA_RPATHS=$(( 0x0020 ))


%check
%if %{with check}
%{aq_dist}/bin/aqueous -version
cmp %{aq_dist}/lib/aqueous/libwlroots-0.20.so %{wlr_prefix}/lib/libwlroots-0.20.so
readelf -d %{aq_dist}/bin/aqueous | grep -F '$ORIGIN/../lib/aqueous'
%endif


%files
%license compositor/LICENSES/*
%{_bindir}/aqueous
%dir %{_libdir}/aqueous
%{_libdir}/aqueous/libwlroots-0.20.so
%{_mandir}/man1/aqueous.1*


%changelog
* Fri Nov 27 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 1.0.11-1
- Initial Fedora package based on the Devario PKGBUILD

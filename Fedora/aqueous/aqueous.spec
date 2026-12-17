# Fedora port of the upstream Aqueous PKGBUILD (repository root, v1.2.1):
# the full session, not just the compositor. Targets Fedora 43/44/45/rawhide.
# Builds fully offline: Zig packages, wlroots, wayland-protocols, the portal
# sources and the Zig toolchain itself are all SourceN.
#
# Layout (same split as the PKGBUILD):
#   aqueous                       meta package: core + session + portal + integrations
#   aqueous-core                  compositor, aqueous-config, aqueousctl, private wlroots
#   aqueous-session               "Aqueous" login session (uwsm), default configuration
#   xdg-desktop-portal-aqueous    screen-sharing portal backend and GTK source picker
#   aqueous-integration-{dms,noctalia,pearl}   shell start-up units
#   aqueous-shell-{dms,noctalia,pearl}         dependency-only shell presets
#   devario-desktop               meta package from packaging/devario/aqueous-desktop:
#                                 Aqueous + Pearl + Pearl Greeter

# Aqueous 1.2.x needs exactly Zig 0.17.1, Fedora ships 0.16.0. The upstream
# toolchain tarball is used at build time only. "--without bundled_zig" uses a
# packaged zig >= 0.17.1 instead.
%bcond bundled_zig 1
# x86-64-v3 like the PKGBUILD. "--without x86_64_v3" builds for Fedora's baseline.
%bcond x86_64_v3 1
# Upstream's wlroots script hard-requires wayland-protocols >= 1.50 (build-time
# XML and headers only); a private copy keeps every Fedora release buildable.
%bcond bundled_wayland_protocols 1
# Fedora has no ghostty package; like upstream's scripts/fedora-install.sh the
# default terminal becomes foot. "--without foot_terminal" keeps ghostty.
%bcond foot_terminal 1
# Not in the root PKGBUILD: aqueous-shell-pearl ships /etc/xdg/aqueous/session.toml
# selecting Pearl, so Pearl works without the Devario meta package. Without
# it a fresh login is shell-free until the user writes ~/.config/aqueous/session.toml.
# With "--without pearl_session_default" the file moves to devario-desktop,
# exactly as in packaging/devario/aqueous-desktop.
%bcond pearl_session_default 1
%bcond check 1
%define _disable_source_fetch 0

%global zig_ver         0.17.1
%global wlroots_ver     0.20.3
%global wp_ver          1.50
%global xdpw_ver        0.8.4
%global arocc_rev       630d99ed60fe61ccabe721f1af60881f8b2adde3
%global gobject_ver     0.11.0-zig-0.17.0-2026-10-02-38-1

%ifarch aarch64
%global zig_arch aarch64
%else
%global zig_arch x86_64
%endif
%global zig_dir         %{_builddir}/zig-%{zig_arch}-linux-%{zig_ver}
%global zig_pkgs        %{_builddir}/zig-system-packages
%global wlr_prefix      %{_builddir}/Aqueous-%{version}/compositor/.deps/wlroots-render-hook
%global wp_prefix       %{_builddir}/wayland-protocols-prefix
%global xdpw_dir        %{_builddir}/xdg-desktop-portal-wlr-%{xdpw_ver}
%global aq_dist         %{_builddir}/aqueous-dist
%global picker_dist     %{_builddir}/aqueous-picker-dist
%global config_dist     %{_builddir}/aqueous-config-dist
%global portal_dist     %{_builddir}/aqueous-portal-dist
%global chooser_dist    %{_builddir}/aqueous-portal-chooser-dist
%global stage_root      %{_builddir}/aqueous-stage
# Hard-coded by upstream's session scripts, units and D-Bus services.
%global aq_libdir       %{_prefix}/lib/aqueous

# PKGBUILD: options=('!strip' '!debug' '!zipman') - "keep tested binary/library
# bytes stable". Same settings as the RPM written by scripts/fedora-install.sh.
%global debug_package %{nil}
%global __os_install_post %{nil}
%global _build_id_links none
# The private patched wlroots must never satisfy or pull in Fedora's wlroots.
%global __provides_exclude ^libwlroots-.*$
%global __requires_exclude ^libwlroots-.*$

Name:           aqueous
Version:        1.5.3
Release:        1%{?dist}
Summary:        Aqueous single-process Wayland compositor

License:        GPL-3.0-only AND MIT
URL:            https://github.com/Seafoam-Labs/Aqueous
Source0:        %{url}/archive/v%{version}/Aqueous-%{version}.tar.gz
# Pinned, patched and sha256-verified by compositor/scripts/build-wlroots-render-hook.sh.
Source1:        https://gitlab.freedesktop.org/wlroots/wlroots/-/archive/%{wlroots_ver}/wlroots-%{wlroots_ver}.tar.gz
Source2:        https://gitlab.freedesktop.org/wayland/wayland-protocols/-/releases/%{wp_ver}/downloads/wayland-protocols-%{wp_ver}.tar.xz
Source3:        https://github.com/emersion/xdg-desktop-portal-wlr/archive/v%{xdpw_ver}/xdg-desktop-portal-wlr-%{xdpw_ver}.tar.gz
# Build-time toolchain (only the one matching the build architecture is used).
Source4:        https://ziglang.org/download/%{zig_ver}/zig-x86_64-linux-%{zig_ver}.tar.xz
Source5:        https://ziglang.org/download/%{zig_ver}/zig-aarch64-linux-%{zig_ver}.tar.xz
# Zig packages from the build.zig.zon files (same set as nix/zig-deps.nix and
# nix/components.nix), consumed through "zig build --system".
Source10:       https://codeberg.org/ifreund/zig-pixman/archive/v0.4.0.tar.gz#/zig-pixman-0.4.0.tar.gz
Source11:       https://codeberg.org/ifreund/zig-wayland/archive/v0.7.0.tar.gz#/zig-wayland-0.7.0.tar.gz
Source12:       https://codeberg.org/ifreund/zig-wlroots/archive/v0.20.3.tar.gz#/zig-wlroots-0.20.3.tar.gz
Source13:       https://codeberg.org/ifreund/zig-xkbcommon/archive/v0.5.0.tar.gz#/zig-xkbcommon-0.5.0.tar.gz
Source14:       https://codeberg.org/ziglang/translate-c/archive/2.0.2.tar.gz#/zig-translate-c-2.0.2.tar.gz
Source15:       https://codeberg.org/ziglang/arocc/archive/%{arocc_rev}.tar.gz#/zig-arocc-%{arocc_rev}.tar.gz
Source16:       https://github.com/ghostty-org/zig-gobject/releases/download/%{gobject_ver}/ghostty-gobject-%{gobject_ver}.tar.gz

# PKGBUILD: arch=('x86_64' 'aarch64')
ExclusiveArch:  x86_64 aarch64

%if %{without bundled_zig}
BuildRequires:  zig >= %{zig_ver}
%endif
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  clang
BuildRequires:  lld
BuildRequires:  llvm
BuildRequires:  meson
BuildRequires:  ninja-build
BuildRequires:  pkgconf-pkg-config
BuildRequires:  patch
BuildRequires:  patchelf
BuildRequires:  binutils
BuildRequires:  tar
BuildRequires:  xz
BuildRequires:  jq
# Only probed with "command -v" by the wlroots script; nothing is downloaded.
BuildRequires:  curl
BuildRequires:  python3
BuildRequires:  scdoc
BuildRequires:  glslang
BuildRequires:  glslc
BuildRequires:  vulkan-headers
# Upstream's wlroots probes are built with -fsanitize=address,undefined.
BuildRequires:  libasan
BuildRequires:  libubsan
BuildRequires:  xorg-x11-server-Xwayland
BuildRequires:  pkgconfig(hwdata)
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  pkgconfig(wayland-server)
BuildRequires:  pkgconfig(wayland-client)
%if %{without bundled_wayland_protocols}
BuildRequires:  pkgconfig(wayland-protocols) >= 1.50
%endif
BuildRequires:  pkgconfig(xkbcommon)
BuildRequires:  pkgconfig(libinput)
BuildRequires:  pkgconfig(libevdev)
BuildRequires:  pkgconfig(pixman-1)
BuildRequires:  pkgconfig(libdrm)
BuildRequires:  pkgconfig(gbm)
BuildRequires:  pkgconfig(egl)
BuildRequires:  pkgconfig(glesv2)
BuildRequires:  pkgconfig(libudev)
BuildRequires:  pkgconfig(libsystemd)
BuildRequires:  pkgconfig(libseat)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libdisplay-info)
BuildRequires:  pkgconfig(libliftoff)
BuildRequires:  pkgconfig(lcms2)
BuildRequires:  pkgconfig(vulkan)
BuildRequires:  pkgconfig(freetype2)
BuildRequires:  pkgconfig(fontconfig)
BuildRequires:  pkgconfig(xcb)
BuildRequires:  pkgconfig(xcb-errors)
BuildRequires:  pkgconfig(xcb-icccm)
BuildRequires:  pkgconfig(xcb-ewmh)
BuildRequires:  pkgconfig(xcb-renderutil)
BuildRequires:  pkgconfig(xwayland)
# aqueous-portal-picker
BuildRequires:  pkgconfig(gtk4)
# bundled xdg-desktop-portal-wlr
BuildRequires:  pkgconfig(libpipewire-0.3)
BuildRequires:  pkgconfig(libspa-0.2)
BuildRequires:  pkgconfig(inih)
%if %{with check}
BuildRequires:  bsdtar
BuildRequires:  ripgrep
BuildRequires:  file
BuildRequires:  gsettings-desktop-schemas
# qmltestrunner-qt6, qmlformat-qt6
BuildRequires:  qt6-qtdeclarative-devel
%endif

Requires:       %{name}-core%{?_isa} = %{version}-%{release}
Requires:       %{name}-session = %{version}-%{release}
Requires:       xdg-desktop-portal-aqueous%{?_isa} = %{version}-%{release}
Requires:       %{name}-integration-dms%{?_isa} = %{version}-%{release}
Requires:       %{name}-integration-noctalia = %{version}-%{release}
Requires:       %{name}-integration-pearl = %{version}-%{release}

%description
Aqueous is a single-process Wayland compositor built on a patched, privately
installed wlroots %{wlroots_ver} with a Vulkan render hook.

This meta package installs the compositor, the "Aqueous" login session, the
screen-sharing portal backend and the start-up units for all supported
shells. Install one aqueous-shell-* preset to pull in a shell.


%package core
Summary:        Aqueous compositor, configuration helper and control client
License:        GPL-3.0-only AND MIT AND 0BSD AND CC-BY-SA-4.0
# Linked libraries are found automatically; these are not link-time visible.
Requires:       xorg-x11-server-Xwayland
Requires:       mesa-dri-drivers
# Also carries the Mesa Vulkan layers (Arch: vulkan-mesa-layers).
Requires:       mesa-vulkan-drivers
Requires:       vulkan-loader
Requires:       pipewire
Requires:       libdecor
Requires:       fontconfig
Requires:       glib2
Requires:       brightnessctl
Requires:       playerctl
Provides:       bundled(wlroots) = %{wlroots_ver}

%description core
The shell-independent part of Aqueous: the compositor with its private
patched wlroots, the canonical aqueous-config helper, the aqueousctl
inspection client and the Aqueous Wayland protocol definitions.


%package session
Summary:        Aqueous login session and shell-neutral desktop configuration
BuildArch:      noarch
Requires:       %{name}-core = %{version}-%{release}
Requires:       bash
Requires:       jq
Requires:       coreutils
Requires:       uwsm
Requires:       dbus
Requires:       systemd
Requires:       grim
Requires:       slurp
Requires:       wl-clipboard
Requires:       libnotify
Requires:       wireplumber
Requires:       xdg-desktop-portal
Requires:       xdg-desktop-portal-gtk
Requires:       gsettings-desktop-schemas
%if %{with foot_terminal}
Requires:       foot
Suggests:       ghostty
%else
Requires:       ghostty
%endif

%description session
The "Aqueous" Wayland session for display managers such as SDDM. The session
runs through uwsm, which manages the compositor life cycle, exports the live
Wayland/XWayland environment and starts and stops graphical-session services.

Default configuration is installed in /etc/xdg/aqueous and copied to
~/.config/aqueous on first login. Select the shell in
~/.config/aqueous/session.toml (or system-wide in /etc/xdg/aqueous).


%package -n xdg-desktop-portal-aqueous
Summary:        Aqueous screen-sharing portal and standalone GTK source picker
License:        GPL-3.0-only AND MIT
Requires:       xdg-desktop-portal
Provides:       bundled(xdg-desktop-portal-wlr) = %{xdpw_ver}

%description -n xdg-desktop-portal-aqueous
A private, renamed build of xdg-desktop-portal-wlr %{xdpw_ver} for Aqueous
together with the GTK source picker used by shell-free sessions.
xdg-desktop-portal-wlr does not need to be installed separately.


%package integration-dms
Summary:        DankMaterialShell integration for the Aqueous session
Requires:       %{name}-session = %{version}-%{release}
Requires:       xdg-desktop-portal-aqueous%{?_isa} = %{version}-%{release}

%description integration-dms
Start-up unit, portal source chooser and plugins that run DankMaterialShell
inside the Aqueous session. Inactive unless DMS is the selected shell.


%package integration-noctalia
Summary:        Noctalia integration for the Aqueous session
BuildArch:      noarch
Requires:       %{name}-session = %{version}-%{release}

%description integration-noctalia
Start-up unit and defaults that run Noctalia inside the Aqueous session.
Inactive unless Noctalia is the selected shell.


%package integration-pearl
Summary:        Pearl shell integration for the Aqueous session
BuildArch:      noarch
Requires:       %{name}-session = %{version}-%{release}

%description integration-pearl
Start-up unit that runs the Pearl shell inside the Aqueous session.
Inactive unless Pearl is the selected shell.


%package shell-dms
Summary:        DankMaterialShell dependency preset for Aqueous
BuildArch:      noarch
Requires:       %{name}-integration-dms = %{version}-%{release}
# Not in Fedora; available from the avengemedia/dms COPR.
Requires:       dms >= 1.6.1

%description shell-dms
Dependency-only preset: installs DankMaterialShell and its Aqueous integration.


%package shell-noctalia
Summary:        Noctalia dependency preset for Aqueous
BuildArch:      noarch
Requires:       %{name}-integration-noctalia = %{version}-%{release}
# Not in Fedora; needs a third-party repository.
Requires:       noctalia

%description shell-noctalia
Dependency-only preset: installs Noctalia and its Aqueous integration.


%package shell-pearl
Summary:        Pearl shell dependency preset for Aqueous
BuildArch:      noarch
Requires:       %{name}-integration-pearl = %{version}-%{release}
Requires:       pearl

%description shell-pearl
Dependency-only preset: installs the Pearl shell and its Aqueous integration.
Unless built without "pearl_session_default" it also selects Pearl as the
system-wide default shell of the Aqueous session
(/etc/xdg/aqueous/session.toml).


%package -n devario-desktop
Summary:        Devario desktop with stable Aqueous, Pearl and Pearl Greeter
License:        GPL-3.0-only
BuildArch:      noarch
Requires:       %{name}-core >= %{version}-%{release}
Requires:       %{name}-session >= %{version}-%{release}
Requires:       xdg-desktop-portal-aqueous >= %{version}-%{release}
Requires:       %{name}-integration-pearl >= %{version}-%{release}
Requires:       %{name}-shell-pearl >= %{version}-%{release}
Requires:       pearl
Requires:       pearl-capture-picker >= 1
Requires:       pearl-greeter
Requires:       rtkit
# Not carried: devario-system-integration (Devario-only package).
Conflicts:      aqueous-desktop
Conflicts:      devario-aqueous-desktop

%description -n devario-desktop
Meta package for the complete Devario desktop: the Aqueous compositor and
session, the Aqueous portal, the Pearl shell with its Aqueous integration and
the Pearl Greeter login screen, with Pearl selected as the session shell.

Note that pearl-greeter selects itself as the display manager for the next
boot when it is installed.


%prep
%autosetup -n Aqueous-%{version}

%if %{with bundled_zig}
%ifarch aarch64
tar -xf %{SOURCE5} -C %{_builddir}
%else
tar -xf %{SOURCE4} -C %{_builddir}
%endif
%endif

%if %{with bundled_wayland_protocols}
tar -xf %{SOURCE2} -C %{_builddir}
%endif

# Bundled portal backend, renamed for Aqueous (PKGBUILD prepare()).
tar -xf %{SOURCE3} -C %{_builddir}
patch --fuzz=0 -d %{xdpw_dir} -Np1 -i "$PWD/packaging/portal/0001-rename-backend-for-aqueous.patch"

# "zig build --system DIR" takes a flat directory of unpacked packages named
# by the hash pinned in build.zig.zon, exactly like upstream's Nix packaging.
zig_pkg() {
    mkdir -p "%{zig_pkgs}/$1"
    tar -xf "$2" --strip-components=1 -C "%{zig_pkgs}/$1"
}
zig_pkg pixman-0.4.0-LClMn_eWAAAa2zACATDpPwjuI5fWlO5cBp_F_M33hnNZ          %{SOURCE10}
zig_pkg wayland-0.7.0-lQa1kuP8AQD5dW7_o-VKLVD_QbqXe7Zob78r2su7Pyex         %{SOURCE11}
zig_pkg wlroots-0.20.3-jmOlcsh0BACce9rpfvzUI4V3AalGg9GE0QQkvRFoHo1c        %{SOURCE12}
zig_pkg xkbcommon-0.5.0-VDqIe8y3AgDU-cGL02xZplwABH3WbpTimrrgbgTgD_3g       %{SOURCE13}
zig_pkg translate_c-2.0.2-Q_BUWvBNBwBgPKQJPblip6M7AHNK_IPNPmyv4rSIQMQc     %{SOURCE14}
zig_pkg aro-0.0.0-JSD1QvCRNwC2O1Jkop9TO6sXb1U1vhrH8FnYK1VdEMKn             %{SOURCE15}
zig_pkg gobject-0.3.2-Skun7LuIogBbEh-6WrLeEzMaRCnOMB3eOf__RaPYSMCZ         %{SOURCE16}


%build
%if %{with bundled_zig}
export PATH="%{zig_dir}:$PATH"
%endif
# Check the compiler before building any component, including helpers.
test "$(zig version)" = %{zig_ver}
export ZIG_GLOBAL_CACHE_DIR=%{_builddir}/zig-global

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
zig_flags="--system %{zig_pkgs} -Dcpu=$zig_cpu -Doptimize=safe"
top=$PWD

# Screen-sharing source picker.
ZIG_LOCAL_CACHE_DIR=%{_builddir}/zig-local-picker \
    zig build --build-file "$top/aqueous-portal-picker/build.zig" $zig_flags \
    --prefix %{picker_dist}

# Canonical configuration helper; Pearl supplies the settings UI.
ZIG_LOCAL_CACHE_DIR=%{_builddir}/zig-local-config \
    zig build --build-file "$top/settingsApplication/build.zig" $zig_flags \
    --prefix %{config_dist}

# Compositor/policy executable and inspection client.
cd "$top/compositor"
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
    zig build $zig_flags -Dxwayland -Dllvm \
    -Dman-pages=true -Dversion-string=%{version} \
    --prefix %{aq_dist} install
cd "$top"

# Bundled xdg-desktop-portal-aqueous %{xdpw_ver}.
sh packaging/portal/build-aqueous-portal.sh %{xdpw_dir} \
    %{_builddir}/aqueous-portal-build %{portal_dist}

# DMS portal chooser.
ZIG_LOCAL_CACHE_DIR=%{_builddir}/zig-local-chooser \
    zig build --build-file "$top/packaging/portal/bridge/build.zig" $zig_flags \
    --prefix %{chooser_dist}


%install
# Every component is staged into its own empty root by upstream's stager (it
# refuses a non-empty destination), adjusted for Fedora, listed and copied.
export AQUEOUS_COMPOSITOR_DIST=%{aq_dist}
export AQUEOUS_CONFIG_BINARY=%{config_dist}/bin/aqueous-config
export AQUEOUS_PICKER_BINARY=%{picker_dist}/bin/aqueous-portal-picker
export AQUEOUS_PORTAL_BINARY=%{portal_dist}/usr/lib/aqueous/xdg-desktop-portal-aqueous
export AQUEOUS_PORTAL_LICENSE=%{xdpw_dir}/LICENSE
export AQUEOUS_PORTAL_CHOOSER_BINARY=%{chooser_dist}/bin/aqueous-dms-portal-chooser

components="core session portal integration-dms integration-noctalia integration-pearl"
rm -rf %{stage_root}
for component in $components; do
    DESTDIR=%{stage_root}/$component PREFIX=%{_prefix} \
        bash packaging/stage-component.sh "$component"
done

# Zig also records the build-local wlroots directory. The installed binary
# must resolve the packaged private library without retaining build paths.
binary=%{stage_root}/core%{_bindir}/aqueous
patchelf --set-rpath '$ORIGIN/../lib/aqueous' "$binary"
test "$(patchelf --print-rpath "$binary")" = '$ORIGIN/../lib/aqueous'

%if %{with foot_terminal}
sed -i 's/^spawn_terminal = "ghostty"$/spawn_terminal = "foot"/' \
    %{stage_root}/session%{_sysconfdir}/xdg/aqueous/wm.toml \
    %{stage_root}/session%{_datadir}/aqueous/wm.toml
grep -qx 'spawn_terminal = "foot"' %{stage_root}/session%{_sysconfdir}/xdg/aqueous/wm.toml
%endif

# Shell selection: the Devario recipe's session.toml (shell = "pearl").
%if %{with pearl_session_default}
selection=shell-pearl
%else
selection=devario-desktop
%endif
components="$components $selection"
install -Dpm0644 packaging/devario/aqueous-desktop/session.toml \
    %{stage_root}/$selection%{_sysconfdir}/xdg/aqueous/session.toml

# List files individually and own only Aqueous-specific directories, like the
# RPM produced by upstream's scripts/fedora-install.sh.
own='^/(usr/lib/aqueous|usr/share/aqueous|usr/share/aqueous-protocols|usr/share/doc/[^/]+|usr/share/licenses/[^/]+|etc/xdg/aqueous|etc/xdg/xdg-desktop-portal-aqueous|etc/xdg/quickshell|usr/lib/systemd/user/[^/]+\.d)(/.*)?$'
for component in $components; do
    root=%{stage_root}/$component
    {
        (cd "$root" && find . -mindepth 1 -type d -printf '/%%P\n') | sort |
            grep -E "$own" | sed 's|^|%%dir |' || :
        (cd "$root" && find . -mindepth 1 -type f -printf '/%%P\n') | sort | sed -E \
            -e 's|^(/etc/.*)$|%%config(noreplace) \1|' \
            -e 's|^(/usr/share/licenses/.*)$|%%license \1|' \
            -e 's|^(/usr/share/doc/.*)$|%%doc \1|'
        # Symlinks (unit wants, DMS plugin links) are never configuration.
        (cd "$root" && find . -mindepth 1 -type l -printf '/%%P\n') | sort
    } > files-$component.list
    cp -a "$root/." %{buildroot}/
done


%check
%if %{with check}
%if %{with bundled_zig}
export PATH="%{zig_dir}:$PATH"
%endif
export ZIG_GLOBAL_CACHE_DIR=%{_builddir}/zig-global
top=$PWD

ZIG_LOCAL_CACHE_DIR=%{_builddir}/zig-local-config \
    zig build --build-file "$top/settingsApplication/build.zig" --system %{zig_pkgs} \
    test test-driver -Dmodel-only=true --prefix %{_builddir}/aqueous-config-tests
AQUEOUS_CONFIG_BINARY=%{config_dist}/bin/aqueous-config \
AQUEOUSCTL_BINARY=%{aq_dist}/bin/aqueousctl \
    settingsApplication/tests/test-packaging.sh
settingsApplication/tests/test-backend.sh %{_builddir}/aqueous-config-tests/bin/aqueous-backend-test

python3 packaging/tests/test-dms-git-packaging.py
bash packaging/tests/test-components.sh

# aqueousctl and its protocol/manual are one feature: reject a partial tree.
for path in \
    bin/aqueous \
    bin/aqueousctl \
    lib/aqueous/libwlroots-0.20.so \
    share/man/man1/aqueousctl.1 \
    share/aqueous-protocols/stable/aqueous-window-info-v1.xml \
    share/aqueous-protocols/stable/aqueous-window-management-v1.xml \
    share/aqueous-protocols/stable/aqueous-input-management-v1.xml \
    share/aqueous-protocols/stable/aqueous-xkb-bindings-v1.xml \
    share/aqueous-protocols/stable/aqueous-xkb-config-v1.xml \
    share/aqueous-protocols/stable/aqueous-libinput-config-v1.xml \
    share/aqueous-protocols/stable/aqueous-layer-shell-v1.xml; do
    test -e "%{aq_dist}/$path" || { echo "build output is missing required file: $path" >&2; exit 1; }
done
test -x %{portal_dist}/usr/lib/aqueous/xdg-desktop-portal-aqueous
cmp %{aq_dist}/lib/aqueous/libwlroots-0.20.so %{wlr_prefix}/lib/libwlroots-0.20.so
readelf -d %{aq_dist}/bin/aqueous | grep -F '$ORIGIN/../lib/aqueous' >/dev/null
if readelf -d %{aq_dist}/bin/aqueous | grep -i 'scenefx' >/dev/null; then
    echo 'compositor still links SceneFX' >&2
    exit 1
fi

# Fedora exposes the Qt tools with a -qt6 suffix, unlike the Arch recipe.
export QMLTESTRUNNER=$(command -v qmltestrunner-qt6)
export QMLFORMAT=$(command -v qmlformat-qt6)
packaging/tests/test-portal-chooser.sh %{chooser_dist}/bin/aqueous-dms-portal-chooser
packaging/tests/test-portal-packaging.sh %{portal_dist}/usr/lib/aqueous/xdg-desktop-portal-aqueous
%endif


%files

%files core -f files-core.list

%files session -f files-session.list

%files -n xdg-desktop-portal-aqueous -f files-portal.list

%files integration-dms -f files-integration-dms.list

%files integration-noctalia -f files-integration-noctalia.list

%files integration-pearl -f files-integration-pearl.list

%files shell-dms

%files shell-noctalia

# Exactly one of the two carries session.toml; rpmbuild rejects an empty
# "-f" list, so the other one gets a plain empty %%files.
%if %{with pearl_session_default}
%files shell-pearl -f files-shell-pearl.list

%files -n devario-desktop
%else
%files shell-pearl

%files -n devario-desktop -f files-devario-desktop.list
%endif


%changelog
* Wed Dec 16 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 1.5.2-1
- Update to 1.5.2: wlroots and zig-wlroots 0.20.3

* Tue Dec 15 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 1.4.5-1
- Update to 1.4.5; the private wayland-protocols copy is now 1.50

* Sat Nov 28 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 1.2.1-3
- Fix the empty file list of the devario-desktop meta package

* Sat Nov 28 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 1.2.1-2
- Add the devario-desktop meta package (packaging/devario/aqueous-desktop)

* Sat Nov 28 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 1.2.1-1
- Update to 1.2.1 and package the full session from the upstream PKGBUILD:
  core, session, portal, shell integrations and presets
- Build with the upstream Zig 0.17.1 toolchain

* Fri Nov 27 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 1.0.11-1
- Initial Fedora package based on the Devario PKGBUILD

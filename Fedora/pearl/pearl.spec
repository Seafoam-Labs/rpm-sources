# Fedora port of the Devario "pearl" split PKGBUILD (packaging/Devario/pearl,
# v1.1.4): pearl + pearl-greeter. One build produces the independently
# installable shell and login greeter. Builds fully offline.
#
# NOTE: upstream's build.zig refuses gtk4 < 4.22.5, glib2 < 2.88.3 and
# pam < 1.7.2 through pkg-config. The versioned BuildRequires below make an
# unsupported Fedora release (43) fail at dependency resolution, not mid-build.

# Pearl needs exactly Zig 0.17.1 (plugins/build-examples.py checks it),
# Fedora ships 0.16.0. The upstream toolchain tarball is used at build time
# only. "--without bundled_zig" uses a packaged zig 0.17.1 instead.
%bcond bundled_zig 1
# The Rust example plugin needs the wasm32-wasip2 standard library
# (rust-std-static-wasm32-wasip2) and a "cargo vendor" tarball created with
# pearl-vendor.sh. Fedora ships wasip1 only as far as I could verify, so this
# is off by default; the C/Zig example plugins are always built.
%bcond rust_example 0
# The PKGBUILD's install hook selects pearl-greeter.service for the next boot
# and enables the appearance sync socket. "--without" only ships the files
# and leaves "pearl-greeter-setup enable" to the administrator.
%bcond greeter_autoenable 1
%bcond check 1

# Keep in sync with plugins/build-examples.py.
%global zig_ver         0.17.1
%global wasmtime_ver    48.0.2
%global wit_bindgen_ver 0.62.0
%global wasm_tools_ver  1.259.0
%global arocc_rev       630d99ed60fe61ccabe721f1af60881f8b2adde3
%global gobject_ver     0.11.0-zig-0.17.0-2026-10-02-38-1

%global zig_dir         %{_builddir}/zig-x86_64-linux-%{zig_ver}
%global zig_pkgs        %{_builddir}/zig-packages
%global zig_cache       %{_builddir}/zig-global-cache
%global wasmtime_dir    %{_builddir}/wasmtime-v%{wasmtime_ver}-x86_64-linux-c-api
%global wit_bindgen_dir %{_builddir}/wit-bindgen-%{wit_bindgen_ver}-x86_64-linux
%global wasm_tools_dir  %{_builddir}/wasm-tools-%{wasm_tools_ver}-x86_64-linux
# Hard-coded by upstream units, D-Bus services and binaries.
%global pearl_libdir    %{_prefix}/lib/pearl

# PKGBUILD: options=('!strip' '!debug'); -Drelease=true strips on its own.
%global debug_package %{nil}
%global __brp_strip %{nil}
%global __brp_strip_comment_note %{nil}
%global __brp_strip_static_archive %{nil}
# Nothing here is built by autotools/meson. Fedora's exported RUSTFLAGS and
# LDFLAGS carry ELF linker options that break the wasm32 plugin builds.
%undefine _auto_set_build_flags

Name:           pearl
# The Arch epoch only preserves ordering from Arch packages once numbered
# 1.0.0rc2; there is no such history on Fedora.
Version:        1.1.4
Release:        2%{?dist}
Summary:        GTK desktop shell exclusively for Aqueous (release candidate)

# Pearl is GPL-3.0-only since 1.1.0. The statically linked Wasmtime runtime
# is Apache-2.0 WITH LLVM-exception; the bundled binding notices are MIT/0BSD.
License:        GPL-3.0-only AND Apache-2.0 WITH LLVM-exception AND MIT AND 0BSD
URL:            https://github.com/Seafoam-Labs/pearl
Source0:        %{url}/archive/v%{version}/pearl-%{version}.tar.gz
# Prebuilt upstream artifacts, exactly as in the PKGBUILD (verified in %%prep).
# libwasmtime.a is linked into pearl-plugin-host; the two tools only run at
# build time.
Source1:        https://github.com/bytecodealliance/wasmtime/releases/download/v%{wasmtime_ver}/wasmtime-v%{wasmtime_ver}-x86_64-linux-c-api.tar.xz
Source2:        https://github.com/bytecodealliance/wit-bindgen/releases/download/v%{wit_bindgen_ver}/wit-bindgen-%{wit_bindgen_ver}-x86_64-linux.tar.gz
Source3:        https://github.com/bytecodealliance/wasm-tools/releases/download/v%{wasm_tools_ver}/wasm-tools-%{wasm_tools_ver}-x86_64-linux.tar.gz
# Build-time toolchain.
Source4:        https://ziglang.org/download/%{zig_ver}/zig-x86_64-linux-%{zig_ver}.tar.xz
# Zig packages from build.zig.zon (shared by the phyto/dome/coral subprojects
# and the counter-zig example plugin); aro is a dependency of translate-c.
Source10:       https://codeberg.org/ziglang/translate-c/archive/2.0.2.tar.gz#/zig-translate-c-2.0.2.tar.gz
Source11:       https://codeberg.org/ziglang/arocc/archive/%{arocc_rev}.tar.gz#/zig-arocc-%{arocc_rev}.tar.gz
Source12:       https://codeberg.org/ifreund/zig-wayland/archive/v0.7.0.tar.gz#/zig-wayland-0.7.0.tar.gz
Source13:       https://github.com/ghostty-org/zig-gobject/releases/download/%{gobject_ver}/ghostty-gobject-%{gobject_ver}.tar.gz
%if %{with rust_example}
# ./pearl-vendor.sh %%{version}
Source20:       pearl-%{version}-vendor.tar.xz
%endif

# PKGBUILD: arch=('x86_64'); the prebuilt Wasm toolchain is x86_64 only.
ExclusiveArch:  x86_64

%if %{without bundled_zig}
BuildRequires:  (zig >= %{zig_ver} with zig < 0.18)
%endif
# The Zig source tree in /usr/share/zig/libpearl and the libpearl-1 link
# library (-Dsystem-core=true).
BuildRequires:  libpearl-devel >= 0.1.1
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  pkgconf-pkg-config
BuildRequires:  tar
BuildRequires:  xz
BuildRequires:  python3 >= 3.14
BuildRequires:  systemd-rpm-macros
# rsvg-convert and glib-compile-resources
BuildRequires:  librsvg2-tools
BuildRequires:  glib2-devel
%if %{with rust_example}
BuildRequires:  cargo
BuildRequires:  rust
BuildRequires:  rust-std-static-wasm32-wasip2
%endif
# Floors enforced by upstream's build.zig.
BuildRequires:  pkgconfig(gtk4) >= 4.22.5
BuildRequires:  pkgconfig(glib-2.0) >= 2.88.3
BuildRequires:  pkgconfig(gio-2.0) >= 2.88.3
BuildRequires:  pkgconfig(gio-unix-2.0) >= 2.88.3
BuildRequires:  pkgconfig(gtk4-layer-shell-0) >= 1.3.0
BuildRequires:  pkgconfig(libpulse) >= 17.0
BuildRequires:  pkgconfig(libpulse-mainloop-glib) >= 17.0
BuildRequires:  pkgconfig(polkit-agent-1) >= 127
BuildRequires:  pkgconfig(pam) >= 1.7.2
BuildRequires:  pkgconfig(wayland-client) >= 1.26.0
BuildRequires:  pkgconfig(wayland-scanner)
BuildRequires:  wayland-protocols-devel
BuildRequires:  pkgconfig(pango)
BuildRequires:  pkgconfig(gdk-pixbuf-2.0)
BuildRequires:  pkgconfig(cairo)
BuildRequires:  pkgconfig(libcurl)
BuildRequires:  pkgconfig(libarchive)
BuildRequires:  pkgconfig(libpng)
BuildRequires:  pkgconfig(libxml-2.0)
BuildRequires:  pkgconfig(libsecret-1)
BuildRequires:  pkgconfig(gtksourceview-5)
BuildRequires:  pkgconfig(enchant-2)
BuildRequires:  cups-devel
# -Dqt-themes=true: isolated Qt 5/6 probes
BuildRequires:  pkgconfig(Qt5Widgets)
BuildRequires:  pkgconfig(Qt6Widgets)
%if %{with check}
# tests/test_greeter_install.py drives "systemctl --root"; the package test uses ldd.
BuildRequires:  systemd
BuildRequires:  glibc-common
%endif

# Linked libraries are picked up automatically; these floors and tools are not.
Requires:       gtk4%{?_isa} >= 4.22.5
Requires:       glib2%{?_isa} >= 2.88.3
Requires:       gtk4-layer-shell%{?_isa} >= 1.3.0
Requires:       libpearl%{?_isa} >= 0.1.1
Requires:       aqueous > 0.7
Requires:       uwsm >= 0.26.7
# The theme generator only accepts "matugen 4.x".
Requires:       matugen >= 4.2.0
Requires:       xdg-desktop-portal
Requires:       xdg-utils
Requires:       glycin-loaders
Requires:       hunspell
Requires:       systemd
Requires:       polkit
Requires:       pam
Requires:       hicolor-icon-theme

Conflicts:      pearl-git
# Capability required by the session dispatcher; bundled in the shell.
Provides:       pearl-capture-picker = 1
Provides:       bundled(wasmtime) = %{wasmtime_ver}

# Arch optdepends. Not carried: mistralrs and nvidia-utils (no Fedora package).
Suggests:       ddcutil
Suggests:       pearl-assistant-runtime
Suggests:       shelly
Suggests:       ghostty
Suggests:       gvfs
Suggests:       gvfs-smb
Suggests:       file-roller
Suggests:       poppler-utils
Suggests:       /usr/bin/ffmpeg
# Used by the pearl.gpu-screen-recorder example plugin (PKGBUILD optdepends).
Suggests:       gpu-screen-recorder
Suggests:       bubblewrap
Suggests:       hunspell-en-US
Suggests:       qtengine
Suggests:       pearl-darkly-style
Suggests:       NetworkManager
Suggests:       bluez
Suggests:       upower
# power-profiles-daemon or tuned-ppd
Suggests:       ppd-service
# CPU scheduler profiles (scxcli and the scx scheduler catalog)
Suggests:       scx-scheds > 1.1.4

%description
Pearl is a GTK 4 desktop shell built exclusively for the Aqueous Wayland
compositor. It provides the panel, launcher, lock screen, settings, an
xdg-desktop-portal backend and a sandboxed WebAssembly plugin host, and it
bundles the Phyto file manager, the Dome system monitor and the Coral text
editor.


%package greeter
Summary:        GTK greetd login screen hosted by ordinary Aqueous
Requires:       gtk4%{?_isa} >= 4.22.5
Requires:       glib2%{?_isa} >= 2.88.3
Requires:       gtk4-layer-shell%{?_isa} >= 1.3.0
Requires:       greetd >= 0.10.3
Requires:       aqueous > 0.7
Requires:       uwsm >= 0.26.7
Requires:       dbus
Requires:       polkit
Requires:       systemd
# pearl-greeter-setup
Requires:       python3 >= 3.14
Requires(post): coreutils
Requires(post): systemd
Requires(post): python3
Requires(preun): systemd
Requires(preun): python3
Conflicts:      pearl-greeter-git
Suggests:       accountsservice
Suggests:       orca
Suggests:       xorg-x11-xinit

%description greeter
Pearl Greeter is a GTK 4 login screen for greetd that runs inside an ordinary
Aqueous session. It does not depend on the Pearl shell.

greetd is started with Pearl's own configuration, /etc/pearl/greetd.toml;
/etc/greetd/config.toml, which Fedora's greetd package owns, is neither read
nor modified. Unless built without "greeter_autoenable", installation selects
pearl-greeter.service as the display manager for the next boot and enables
the appearance sync socket. The running session is never restarted.
Undo with:
  %{pearl_libdir}/pearl-greeter-setup restore


%prep
# Same artifacts and checksums as the 0.2.9 PKGBUILD (later ones list SKIP).
sha256sum -c - <<'EOF'
d9a2b5dfaf688035f288a7ae81a4b96c3acdd3e849262c2ab577b61908c3f9f9  %{SOURCE1}
3e81cc6523729f7532b4aa7968648a04abf0c711b7d1677150e9121f4e6458fe  %{SOURCE2}
3e9b374b4c7715b771b69bf0d65a337990ed4546ec5e97e01c0ff587dfc52160  %{SOURCE3}
EOF

%autosetup -n pearl-%{version}
tar -xf %{SOURCE1} -C %{_builddir}
tar -xf %{SOURCE2} -C %{_builddir}
tar -xf %{SOURCE3} -C %{_builddir}
%if %{with bundled_zig}
tar -xf %{SOURCE4} -C %{_builddir}
%endif

# build.zig.zon has path dependencies on ../libpearl (and ../../../libpearl in
# the subprojects): the packaged source tree, as in the PKGBUILD's prepare().
test -f %{_datadir}/zig/libpearl/build.zig
ln -sfn %{_datadir}/zig/libpearl %{_builddir}/libpearl

# A flat directory of unpacked Zig packages named by the hash pinned in
# build.zig.zon. ZIG_LOCAL_PKG_DIR points every "zig build" at it (the main
# project, the three subprojects and the counter-zig example plugin), so
# nothing is fetched.
zig_pkg() {
    mkdir -p "%{zig_pkgs}/$1"
    tar -xf "$2" --strip-components=1 -C "%{zig_pkgs}/$1"
}
zig_pkg translate_c-2.0.2-Q_BUWvBNBwBgPKQJPblip6M7AHNK_IPNPmyv4rSIQMQc     %{SOURCE10}
zig_pkg aro-0.0.0-JSD1QvCRNwC2O1Jkop9TO6sXb1U1vhrH8FnYK1VdEMKn             %{SOURCE11}
zig_pkg wayland-0.7.0-lQa1kuP8AQD5dW7_o-VKLVD_QbqXe7Zob78r2su7Pyex         %{SOURCE12}
zig_pkg gobject-0.3.2-Skun7LuIogBbEh-6WrLeEzMaRCnOMB3eOf__RaPYSMCZ         %{SOURCE13}

%if %{with rust_example}
# Replaces the PKGBUILD's "cargo fetch": build-examples.py runs
# "cargo build --locked --offline" with this CARGO_HOME.
mkdir -p .cache/plugin-cargo
tar -xf %{SOURCE20} -C .cache/plugin-cargo
cat > .cache/plugin-cargo/config.toml <<EOF
[source.crates-io]
replace-with = "vendored-sources"

[source.vendored-sources]
directory = "$PWD/.cache/plugin-cargo/vendor"
EOF
%else
# install.sh copies a fixed allowlist of example plugins.
# Drop only counter-rust, whatever else the list holds in this release.
grep -q '^ *for example in .* counter-rust ' packaging/install.sh
sed -i '/^ *for example in /s/ counter-rust / /' packaging/install.sh
! grep -q '^ *for example in .*counter-rust' packaging/install.sh
%endif

# Since 1.1.4 plugins/build-examples.py builds the Zig example plugins with
# "--system <source root>/zig-pkg" (the PKGBUILD fills that directory with
# "zig build --fetch=all"). Point it at the offline package directory.
test ! -e zig-pkg
ln -s %{zig_pkgs} zig-pkg

# The stock PAM stack is Arch-style but only includes system-auth, which
# Fedora (authselect) provides as well. Nothing to adapt.


%build
%if %{with bundled_zig}
export PATH="%{zig_dir}:$PATH"
%endif
test "$(zig version)" = %{zig_ver}
export ZIG_GLOBAL_CACHE_DIR=%{zig_cache}
export ZIG_LOCAL_PKG_DIR=%{zig_pkgs}
%if %{with rust_example}
export CARGO_HOME="$PWD/.cache/plugin-cargo"
%endif

python3 plugins/build-examples.py --fixtures %{!?with_rust_example:--skip-rust} \
    --wit-bindgen %{wit_bindgen_dir}/wit-bindgen \
    --wasm-tools %{wasm_tools_dir}/wasm-tools

zig build install build-greeter -Dsystem-core=true -Dversion=%{version} -Dqt-themes=true -Doptimize=safe -Drelease=true -Dcpu=baseline \
    -Dwasm-plugins=true -Dwasmtime-prefix=%{wasmtime_dir}

for subproject in phyto dome coral; do
    (cd subprojects/$subproject && zig build -Dsystem-core=true -Doptimize=safe -Dcpu=baseline)
done


%install
# Includes the standalone Settings binary, desktop identity, icon and metadata.
PEARL_PLUGIN_EXAMPLES_DIR="$PWD/.cache/plugin-examples" \
    DESTDIR=%{buildroot} bash packaging/install.sh

coral=subprojects/coral/zig-out
install -Dpm0755 $coral/bin/coral %{buildroot}%{_bindir}/coral
install -Dpm0644 $coral/share/applications/org.aqueous.Coral.desktop \
    %{buildroot}%{_datadir}/applications/org.aqueous.Coral.desktop
install -Dpm0644 $coral/share/metainfo/org.aqueous.Coral.metainfo.xml \
    %{buildroot}%{_metainfodir}/org.aqueous.Coral.metainfo.xml
install -Dpm0644 $coral/share/icons/hicolor/scalable/apps/org.aqueous.Coral.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/org.aqueous.Coral.svg
install -Dpm0644 $coral/share/coral/styles/coral-dark.xml \
    %{buildroot}%{_datadir}/coral/styles/coral-dark.xml
install -Dpm0644 $coral/share/coral/styles/coral-light.xml \
    %{buildroot}%{_datadir}/coral/styles/coral-light.xml

dome=subprojects/dome/zig-out
install -Dpm0755 $dome/bin/dome %{buildroot}%{_bindir}/dome
install -Dpm0644 $dome/share/applications/org.aqueous.Dome.desktop \
    %{buildroot}%{_datadir}/applications/org.aqueous.Dome.desktop
install -Dpm0644 $dome/share/metainfo/org.aqueous.Dome.metainfo.xml \
    %{buildroot}%{_metainfodir}/org.aqueous.Dome.metainfo.xml
install -Dpm0644 $dome/share/icons/hicolor/scalable/apps/org.aqueous.Dome.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/org.aqueous.Dome.svg

install -Dpm0755 subprojects/phyto/zig-out/bin/phyto %{buildroot}%{_bindir}/phyto
install -Dpm0644 subprojects/phyto/packaging/org.aqueous.Phyto.desktop \
    %{buildroot}%{_datadir}/applications/org.aqueous.Phyto.desktop
install -Dpm0644 subprojects/phyto/resources/org.aqueous.Phyto.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/org.aqueous.Phyto.svg

# pearl-greeter: stage.py requires a directory that does not exist yet.
payload=$(mktemp -d %{_builddir}/pearl-greeter-package.XXXXXX)
python3 packaging/greeter/stage.py --system-package --dest "$payload/root"
cp -R --preserve=mode,timestamps "$payload/root/." %{buildroot}/
rm -r "$payload"
# Describes the pacman package and its install hook.
rm %{buildroot}%{_docdir}/pearl-greeter/ARCH_PACKAGE.md

# Upstream's hook installs its greetd configuration only when
# /etc/greetd/config.toml does not exist. Fedora's greetd package always ships
# that file (agreety on a text console), so the greeter would never be
# configured. Give pearl-greeter.service its own configuration instead.
sed 's|^# Installed as /etc/greetd/config.toml only when no configuration exists\.$|# greetd configuration of pearl-greeter.service (not /etc/greetd/config.toml).|' \
    %{buildroot}%{_datadir}/pearl-greeter/greetd.toml > greetd.toml.fedora
install -Dpm0644 greetd.toml.fedora %{buildroot}%{_sysconfdir}/pearl/greetd.toml
sed -i 's|^ExecStart=/usr/bin/greetd --config /etc/greetd/config.toml$|ExecStart=/usr/bin/greetd --config /etc/pearl/greetd.toml|' \
    %{buildroot}%{_unitdir}/pearl-greeter.service
grep -qx 'ExecStart=/usr/bin/greetd --config /etc/pearl/greetd.toml' \
    %{buildroot}%{_unitdir}/pearl-greeter.service

# State directories from pearl-greeter.tmpfiles and pearl-greeter-setup.
install -d %{buildroot}/var/empty/pearl-greeter
install -d %{buildroot}%{_sharedstatedir}/pearl-greeter
install -d %{buildroot}%{_localstatedir}/cache/pearl-greeter
install -d %{buildroot}%{_sharedstatedir}/pearl-greeter-setup


%check
%if %{with check}
%if %{with bundled_zig}
export PATH="%{zig_dir}:$PATH"
%endif
export ZIG_GLOBAL_CACHE_DIR=%{zig_cache}
export ZIG_LOCAL_PKG_DIR=%{zig_pkgs}
# test-plugin-host loads every example plugin, including counter-rust.
zig build test -Dsystem-core=true test-adapter-unit test-bindings test-release-tools %{?with_rust_example:test-plugin-host} \
    test-capture-picker test-greeter-unit test-greeter-sync \
    -Doptimize=safe -Dcpu=baseline \
    -Dwasm-plugins=true -Dwasmtime-prefix=%{wasmtime_dir}
python3 tests/test_greeter_package.py
python3 tests/test_greeter_install.py
for subproject in phyto dome coral; do
    (cd subprojects/$subproject && zig build test -Dsystem-core=true -Doptimize=safe -Dcpu=baseline)
done
%endif


%post
%systemd_user_post pearl.service

%preun
%systemd_user_preun pearl.service

%postun
%systemd_user_postun pearl.service


# --- pearl-greeter scriptlets: port of pearl-greeter.install (v0.5.0) --------
# post_install/post_upgrade -> %%post ($1 == 1 / $1 > 1), pre_remove ->
# %%preun ($1 == 0). The pearl-greeter user is created by RPM itself from the
# packaged sysusers.d file (Fedora 42+). The hook's /etc/greetd/config.toml
# handling is not ported: the unit uses the packaged /etc/pearl/greetd.toml.

%post greeter
%tmpfiles_create pearl-greeter.conf
%if %{with greeter_autoenable}
if [ $1 -eq 1 ]; then
    # Offline unit-file changes only: the running session is not restarted.
    %{pearl_libdir}/pearl-greeter-setup enable &&
        echo 'Pearl Greeter service is selected for the next boot. Restore the previous setup with: %{pearl_libdir}/pearl-greeter-setup restore' || :
fi
# The appearance sync socket must be live on every install and upgrade;
# activate it only when missing so a running socket is never disturbed.
if ! { systemctl is-enabled --quiet pearl-greeter-sync.socket &&
       systemctl is-active --quiet pearl-greeter-sync.socket; } 2>/dev/null; then
    systemctl enable --now pearl-greeter-sync.socket >/dev/null 2>&1 ||
        echo 'Activate appearance sync later: systemctl enable --now pearl-greeter-sync.socket'
fi
%endif
exit 0

%preun greeter
if [ $1 -eq 0 ]; then
    %{pearl_libdir}/pearl-greeter-setup restore || :
    systemctl disable --now pearl-greeter-sync.socket >/dev/null 2>&1 || :
fi


%files
%dir %{_licensedir}/%{name}
%license %{_licensedir}/%{name}/*
%doc %{_docdir}/%{name}
%{_bindir}/pearl
%{_bindir}/pearlctl
%{_bindir}/pearl-lock
%{_bindir}/pearl-settings
%{_bindir}/pearl-themes
%{_bindir}/pearl-agent
%{_bindir}/pearl-plugin-host
%{_bindir}/coral
%{_bindir}/dome
%{_bindir}/phyto
%dir %{pearl_libdir}
%{pearl_libdir}/xdg-desktop-portal-pearl
%{pearl_libdir}/pearl-capture-picker
%{pearl_libdir}/pearl-preview-helper
%{pearl_libdir}/pearl-qt5-probe
%{pearl_libdir}/pearl-qt6-probe
%{pearl_libdir}/qt-environment.sh
%{_userunitdir}/pearl.service
%{_userunitdir}/xdg-desktop-portal-pearl.service
%config(noreplace) %{_sysconfdir}/pam.d/pearl
%dir %{_sysconfdir}/pearl
%config(noreplace) %{_sysconfdir}/pearl/portal-policy.conf
%{_datadir}/applications/org.aqueous.Pearl.Settings.desktop
%{_datadir}/applications/org.aqueous.Pearl.Agent.desktop
%{_datadir}/applications/org.aqueous.Coral.desktop
%{_datadir}/applications/org.aqueous.Dome.desktop
%{_datadir}/applications/org.aqueous.Phyto.desktop
%{_datadir}/icons/hicolor/scalable/apps/org.aqueous.Pearl.Settings.svg
%{_datadir}/icons/hicolor/scalable/apps/org.aqueous.Coral.svg
%{_datadir}/icons/hicolor/scalable/apps/org.aqueous.Dome.svg
%{_datadir}/icons/hicolor/scalable/apps/org.aqueous.Phyto.svg
%{_metainfodir}/org.aqueous.Pearl.Settings.metainfo.xml
%{_metainfodir}/org.aqueous.Coral.metainfo.xml
%{_metainfodir}/org.aqueous.Dome.metainfo.xml
%{_datadir}/dbus-1/services/org.freedesktop.impl.portal.desktop.pearl.service
%{_datadir}/xdg-desktop-portal/pearl-portals.conf
%{_datadir}/xdg-desktop-portal/portals/pearl.portal
%dir %{_datadir}/uwsm/env-aqueous.d
%{_datadir}/uwsm/env-aqueous.d/60-pearl-qt.sh
%{_datadir}/pearl/
%{_datadir}/coral/


%files greeter
%dir %{_licensedir}/pearl-greeter
%license %{_licensedir}/pearl-greeter/*
%doc %{_docdir}/pearl-greeter
%{_bindir}/pearl-greeter
%dir %{pearl_libdir}
%{pearl_libdir}/pearl-greeter-session
%{pearl_libdir}/pearl-greeter-host
%{pearl_libdir}/pearl-greeter-sync
%{pearl_libdir}/pearl-greeter-x11
%{pearl_libdir}/pearl-greeter-init
%{pearl_libdir}/pearl-greeter-setup
%dir %{_sysconfdir}/pearl
%config(noreplace) %{_sysconfdir}/pearl/greeter.json
%config(noreplace) %{_sysconfdir}/pearl/greetd.toml
%{_unitdir}/pearl-greeter.service
%{_unitdir}/pearl-greeter-sync.socket
%{_unitdir}/pearl-greeter-sync@.service
%{_sysusersdir}/pearl-greeter.conf
%{_tmpfilesdir}/pearl-greeter.conf
%{_datadir}/polkit-1/actions/org.aqueous.Pearl.Greeter.Appearance.policy
%{_datadir}/pearl-greeter/
%ghost %dir %attr(0755,root,root) /var/empty/pearl-greeter
%ghost %dir %attr(0700,pearl-greeter,pearl-greeter) %{_sharedstatedir}/pearl-greeter
%ghost %dir %attr(0700,pearl-greeter,pearl-greeter) %{_localstatedir}/cache/pearl-greeter
%ghost %dir %attr(0700,root,root) %{_sharedstatedir}/pearl-greeter-setup


%changelog
* Mon Dec 14 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 1.1.4-1
- Update to 1.1.4: two new example plugins, examples built against zig-pkg

* Thu Dec 10 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 1.1.0-1
- Update to 1.1.0: build against the packaged libpearl (-Dsystem-core=true)
- License is now GPL-3.0-only

* Sat Nov 28 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 0.5.0-2
- pearl-greeter: start greetd with its own /etc/pearl/greetd.toml; Fedora's
  greetd always ships /etc/greetd/config.toml, so the greeter was never used

* Sat Nov 28 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 0.5.0-1
- Update to 0.5.0 (packaging/Devario/pearl)
- Build with the upstream Zig 0.17.1 toolchain
- Follow the new greeter install hook: existing greetd configuration is kept

* Fri Nov 27 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 0.2.9-1
- Initial Fedora package based on the Devario PKGBUILD

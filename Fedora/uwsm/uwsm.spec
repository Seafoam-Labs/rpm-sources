# Needed by pearl / pearl-greeter (uwsm >= 0.26.7).
%define _disable_source_fetch 0

Name:           uwsm
Version:        0.27.2
Release:        1%{?dist}
Summary:        Universal Wayland Session Manager

License:        MIT
URL:            https://github.com/Vladimir-csp/uwsm
Source0:        %{url}/archive/v%{version}/uwsm-%{version}.tar.gz

BuildArch:      noarch

BuildRequires:  meson >= 1.3.0
BuildRequires:  python3 >= 3.10
BuildRequires:  scdoc
BuildRequires:  systemd-rpm-macros
# meson.build refuses to configure without these modules.
BuildRequires:  python3-dbus
BuildRequires:  python3-pyxdg

Requires:       python3 >= 3.10
Requires:       python3-dbus
Requires:       python3-pyxdg
Requires:       systemd
# waitpid
Requires:       util-linux
# "uwsm select" menu, failed-unit notifications (fumon)
Recommends:     newt
Recommends:     libnotify
Suggests:       fuzzel

%description
UWSM wraps standalone Wayland compositors into a set of systemd user units on
the fly. This provides robust session management including environment,
XDG autostart support, bi-directional binding with the login session, and
clean shutdown.

Also included: uwsm-app and uwsm-terminal launchers, uuctl (a menu for user
units), fumon (failed unit monitor), ttyautolock and wait-tray. None of the
optional services is enabled by default.


%prep
%autosetup


%build
# The archive has no .git; version.sh falls back to its built-in version.
%meson \
    -Ddocdir=%{_pkgdocdir} \
    -Dpython-bin=%{python3} \
    -Duuctl=enabled \
    -Duwsm-app=enabled \
    -Dwait-tray=enabled \
    -Dfumon=enabled \
    -Dfumon-preset=disabled \
    -Dttyautolock=enabled \
    -Dttyautolock-preset=disabled
%meson_build


%install
%meson_install


%post
%systemd_user_post fumon.service

%preun
%systemd_user_preun fumon.service

%postun
%systemd_user_postun fumon.service


%files
%dir %{_licensedir}/%{name}
%license %{_licensedir}/%{name}/LICENSE
%doc %{_pkgdocdir}
%{_bindir}/uwsm
%{_bindir}/uwsm-app
%{_bindir}/uwsm-terminal
%{_bindir}/uwsm-terminal-scope
%{_bindir}/uwsm-terminal-service
%{_bindir}/uuctl
%{_bindir}/fumon
%{_bindir}/ttyautolock
%{_bindir}/wait-tray
%{_libexecdir}/uwsm/
%{_datadir}/uwsm/
%{_datadir}/applications/uuctl.desktop
%{_userunitdir}/app-graphical.slice
%{_userunitdir}/background-graphical.slice
%{_userunitdir}/session-graphical.slice
%{_userunitdir}/fumon.service
%{_userunitdir}/ttyautolock@.service
%{_userunitdir}/wayland-session-bindpid@.service
%{_userunitdir}/wayland-session-envelope@.target
%{_userunitdir}/wayland-session-pre@.target
%{_userunitdir}/wayland-session-shutdown.target
%{_userunitdir}/wayland-session-waitenv.service
%{_userunitdir}/wayland-session-xdg-autostart@.target
%{_userunitdir}/wayland-session@.target
%{_userunitdir}/wayland-wm-app-daemon.service
%{_userunitdir}/wayland-wm-env@.service
%{_userunitdir}/wayland-wm@.service
%{_userpresetdir}/80-fumon.preset
%{_userpresetdir}/80-ttyautolock.preset
%{_mandir}/man1/uwsm.1*
%{_mandir}/man1/uwsm-app.1*
%{_mandir}/man1/uuctl.1*
%{_mandir}/man1/fumon.1*
%{_mandir}/man1/ttyautolock.1*
%{_mandir}/man3/uwsm-plugins.3*


%changelog
* Fri Nov 27 2026 Piotr Gorski <lucjan.lucjanov@gmail.com> - 0.27.2-1
- Initial package for the seafoam-labs repository

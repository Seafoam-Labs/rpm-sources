# Seafoam Labs packages for Fedora

Fedora builds of the [Seafoam Labs](https://github.com/Seafoam-Labs) desktop: the
Aqueous Wayland compositor and session, the Pearl shell and the Pearl Greeter
login screen, plus the dependencies Fedora does not ship in a suitable version.

## Setup

Enable the repository:

```
sudo dnf copr enable sirlucjan/seafoam-labs
```

Install the complete desktop (Aqueous, Pearl and Pearl Greeter):

```
sudo dnf install devario-desktop
```

Or install only the Aqueous session with the Pearl shell and keep your current
display manager:

```
sudo dnf install aqueous aqueous-shell-pearl
```

Then log out and choose **Aqueous** in the session list of your display manager.

## Good to know

- **Fedora release.** Pearl needs GTK 4.22.5, GLib 2.88.3, PAM 1.7.2 and
  polkit 127, so it is available for Fedora 44 and newer only.
- **Login screen.** `pearl-greeter` (pulled in by `devario-desktop`) selects
  itself as the display manager for the next boot. It never restarts the
  running session. To return to the previous display manager:

  ```
  sudo /usr/lib/pearl/pearl-greeter-setup restore
  ```

- **Shell selection.** `aqueous-shell-pearl` makes Pearl the default shell of
  the Aqueous session through `/etc/xdg/aqueous/session.toml`. A per-user
  choice goes into `~/.config/aqueous/session.toml`. Without a shell preset
  the session starts shell-free.
- **Terminal.** The default terminal is `foot`, because Fedora has no
  `ghostty` package. Change `spawn_terminal` in `~/.config/aqueous/wm.toml`
  to use another one.
- **Other shells.** `aqueous-shell-dms` and `aqueous-shell-noctalia` need
  DankMaterialShell or Noctalia from a third-party repository.

## Packages

| Package | Contents |
| --- | --- |
| `devario-desktop` | Meta package: Aqueous, Pearl and Pearl Greeter |
| `aqueous` | Meta package: compositor, session, portal and shell integrations |
| `aqueous-core` | Compositor, `aqueous-config`, `aqueousctl` |
| `aqueous-session` | The "Aqueous" login session and default configuration |
| `xdg-desktop-portal-aqueous` | Screen-sharing portal backend and source picker |
| `aqueous-integration-pearl`, `-dms`, `-noctalia` | Shell start-up units |
| `aqueous-shell-pearl`, `-dms`, `-noctalia` | Shell presets (dependencies only) |
| `pearl` | Pearl shell with the Phyto, Dome and Coral applications |
| `pearl-greeter` | GTK login screen for greetd |
| `uwsm` | Universal Wayland Session Manager, required by the session |
| `matugen` | Color scheme generator (4.x), required by Pearl's themes |

## Sources and support

The spec files live in
[Seafoam-Labs/rpm-sources](https://github.com/Seafoam-Labs/rpm-sources) under
`Fedora/`. For source code, documentation, bug reports and feature requests,
please visit the [Seafoam Labs GitHub organization](https://github.com/Seafoam-Labs).

These packages are maintained by Seafoam Labs and are not officially supported
by the Fedora Project.

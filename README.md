# Seafoam Labs — RPM Packaging

This repository contains the RPM packaging sources maintained by [Seafoam Labs](https://www.seafoam-labs.org/), bringing the Aqueous Wayland compositor, the Pearl desktop shell, sched_ext schedulers and tools, and related software to Fedora Linux.

Packages are distributed through [Fedora COPR](https://copr.fedorainfracloud.org/coprs/sirlucjan/seafoam-labs/). The repository also provides dependencies where the versions required by our software are not available in Fedora's repositories.

## Installation

Pearl requires **Fedora 44 or newer** due to its GTK, GLib, PAM, and polkit requirements. See the COPR project for available builds and target releases.

### Enable the repository

```sh
sudo dnf copr enable sirlucjan/seafoam-labs
```

### Install the desktop

Choose one of the following installation options.

**Complete desktop — Aqueous, Pearl, and Pearl Greeter:**

```sh
sudo dnf install devario-desktop
```

> [!IMPORTANT]
> Installing `devario-desktop` also installs Pearl Greeter, which changes the default display manager for the next boot. Your current session is not restarted.

**Aqueous with Pearl — retain your existing display manager:**

```sh
sudo dnf install aqueous aqueous-shell-pearl
```

Log out and select **Aqueous** from your display manager's session menu. If you installed the complete desktop, reboot when ready to switch to Pearl Greeter.

### Install sched_ext schedulers

The `scx-scheds` package provides CPU schedulers from the [sched-ext/scx](https://github.com/sched-ext/scx) project and their management tools. It can be installed independently of Aqueous and Pearl.

```sh
sudo dnf install scx-scheds
```

Use `scxcli` to list and manage installed schedulers, or `scxtui` for an interactive terminal interface:

```sh
scxcli list
scxtui
```

Scheduler management is based on `scx.service`. A kernel with sched_ext support is required. See the [upstream documentation](https://github.com/sched-ext/scx) for further information on schedulers and kernel compatibility.

### Update packages

```sh
sudo dnf upgrade --refresh
```

## Packages

| Package | Description |
| --- | --- |
| `devario-desktop` | Metapackage for the full Aqueous and Pearl desktop, including the greeter. |
| `aqueous` | Metapackage for the compositor, session, portal, and shell integration components. |
| `aqueous-core` | Wayland compositor and the `aqueous-config` and `aqueousctl` utilities. |
| `aqueous-session` | Login session and default desktop configuration. |
| `xdg-desktop-portal-aqueous` | Portal backend for screen sharing and source selection. |
| `aqueous-integration-pearl` | Session integration for Pearl. |
| `aqueous-integration-dms` | Session integration for DankMaterialShell. |
| `aqueous-integration-noctalia` | Session integration for Noctalia. |
| `aqueous-shell-pearl` | Dependency preset for the Pearl shell. |
| `aqueous-shell-dms` | Dependency preset for DankMaterialShell. |
| `aqueous-shell-noctalia` | Dependency preset for Noctalia. |
| `pearl` | Desktop shell, including the Phyto, Dome, and Coral applications. |
| `pearl-greeter` | GTK-based login greeter for greetd. |
| `scx-scheds` | sched_ext CPU schedulers and management tools (`scxcli`, `scxtui`, and `scx.service`). |
| `uwsm` | Universal Wayland Session Manager. |
| `matugen` | Material You color scheme generator required by Pearl's theming system. |

## Configuration and recovery

### Display manager

To restore the display manager that was configured before installing Pearl Greeter, run:

```sh
sudo /usr/lib/pearl/pearl-greeter-setup restore
```

### Shell selection

The `aqueous-shell-pearl` preset configures Pearl as the default shell through `/etc/xdg/aqueous/session.toml`. Users can override this selection in `~/.config/aqueous/session.toml`.

Without a shell preset, Aqueous starts without a desktop shell. DankMaterialShell and Noctalia must be obtained from third-party repositories before their respective presets can be installed.

### Default terminal

The Fedora packages use `foot` as the default terminal. To select a different terminal, edit the `spawn_terminal` setting in `~/.config/aqueous/wm.toml`.

## Packaging and contributions

RPM spec files and associated packaging sources are maintained in [`Fedora/`](Fedora/).

- Report RPM packaging, dependency, and installation issues in the [rpm-sources issue tracker](https://github.com/Seafoam-Labs/rpm-sources/issues).
- Report application-specific bugs and feature requests in the corresponding upstream project.
- Submit packaging fixes and improvements through pull requests to this repository.

When reporting a packaging issue, include your Fedora version, system architecture, affected package version, and relevant error output.

## Links

- [Seafoam Labs](https://www.seafoam-labs.org/)
- [Seafoam Labs on GitHub](https://github.com/Seafoam-Labs)
- [sched-ext/scx](https://github.com/sched-ext/scx)
- [Pearl documentation](https://www.seafoam-labs.org/pearl/overview)
- [Fedora COPR repository](https://copr.fedorainfracloud.org/coprs/sirlucjan/seafoam-labs/)

---

These packages are maintained by Seafoam Labs and are distributed independently of Fedora's official package repositories.

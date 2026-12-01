# Autostart Link Studio with the default scene and virtual camera (Arch Linux)

This guide starts Link Studio at login, applies your default scene (preset), and starts the
virtual camera. Everything runs locally. No network access is needed.

Status: the `--virtual-camera` flag is new and not yet in a released version. Check that your build has it with
`link-studio --help` before relying on it.

## 1. What "scene" means

Link Studio stores scenes as presets in `~/.config/link-studio/presets.json`. The index of the
default scene is stored there as `"default_index"`.

When the app starts and a default scene exists, it applies the scene after the window opens:

- about 1.2 s after the window opens, or about 0.1 s with `--no-preview`.

Applying a scene sets:

- camera mode (Normal, AI Tracking, Whiteboard, etc.), tracking speed
- zoom, pan, tilt, framing, exposure, white balance, focus
- image controls: brightness, contrast, saturation, hue, sharpness, anti-flicker
- HDR, mirror, gesture zoom, privacy
- noise cancellation or audio mode
- software effect settings: effect mode (for example Background blur or Natural bokeh), person
  model (Landscape or Standard), mask update interval, intensity, background colour

The virtual camera switch is **not** part of a scene. Applying a scene does not start the virtual
camera.

### Create and mark the default scene

1. Open Link Studio and configure the camera.
2. In the **Scene presets** section, click **Save** on the **Save current scene** row and enter a name.
3. In the scene list, click the star button on the scene's row. Its tooltip is **Set as default**.
   The row subtitle then starts with `Default ·`.

To unset it, click the filled star, whose tooltip is **Remove as default**.

## 2. Start the virtual camera at launch

Use the flag:

```bash
link-studio --virtual-camera
```

Behaviour: once the default scene has been applied and the preview has its first frame, the
virtual camera starts once. If no virtual camera device exists, Link Studio shows a toast that
says to run `link-studio-setup-virtual-camera`.

The virtual camera needs the `v4l2loopback` kernel module with a device named
**Link Studio Virtual Camera**, normally `/dev/video20`.

- For a single session, run `link-studio-setup-virtual-camera`. It loads the module until the
  next reboot and writes nothing persistent.
- For every boot, follow section 3.

## 3. Boot-time setup (one time, needs root)

Run these commands yourself. They are not run by Link Studio.

### 3.1 Install the packages

Find the headers package that matches your running kernel:

```bash
pacman -Qoq /usr/lib/modules/$(uname -r)/vmlinuz
```

This prints the kernel package name, for example `linux`. The headers package is then
`linux-headers` (for `linux-lts`, use `linux-lts-headers`; for other kernels, use
`<kernel>-headers`).

```bash
sudo pacman -S --needed v4l2loopback-dkms v4l2loopback-utils linux-headers
```

Replace `linux-headers` with the matching headers package if it differs.

### 3.2 Configure the device

Create `/etc/modprobe.d/v4l2loopback.conf` with this single line:

```text
options v4l2loopback devices=1 video_nr=20 card_label="Link Studio Virtual Camera" exclusive_caps=1
```

`exclusive_caps=1` makes the device advertise itself as a capture device, like a real webcam.
Without it, v4l2loopback devices are often exposed as output-only and may not appear in some
applications' camera lists. This is the general v4l2loopback behaviour. Whether Chromium-based
clients (Google Meet in Chrome, Slack, Microsoft Teams) pick the device up on your system has not
been tested; see section 6.

### 3.3 Load the module at boot

Create `/etc/modules-load.d/v4l2loopback.conf` with this line:

```text
v4l2loopback
```

### 3.4 Load it now, or reboot

Reboot, or reload the module:

```bash
sudo modprobe -r v4l2loopback && sudo modprobe v4l2loopback
```

Unloading fails with "in use" if a program still has the device open. Close the browser, call or
Link Studio first.

### 3.5 Verify

```bash
v4l2-ctl --list-devices
lsmod | grep v4l2loopback
```

The first command should list **Link Studio Virtual Camera** with a node such as `/dev/video20`.
The second should show the `v4l2loopback` module.

## 4. Start Link Studio at login

Choose one option.

### Option 1: XDG autostart (simplest)

First confirm the binary path:

```bash
command -v link-studio
```

On Arch, the AUR package installs `/usr/bin/link-studio`. If the output differs, use that path in
`Exec=`.

Create `~/.config/autostart/link-studio.desktop`:

```ini
[Desktop Entry]
Type=Application
Name=Link Studio
Exec=link-studio --virtual-camera
Icon=io.github.linkstudio.LinkStudio
Terminal=false
X-GNOME-Autostart-enabled=true
```

`Icon=` matches the app's desktop entry in `data/io.github.linkstudio.LinkStudio.desktop`.

### Option 2: systemd user unit

Create `~/.config/systemd/user/link-studio.service`:

```ini
[Unit]
Description=Link Studio with virtual camera
PartOf=graphical-session.target
After=graphical-session.target

[Service]
ExecStart=/usr/bin/link-studio --virtual-camera
Restart=on-failure
RestartSec=5

[Install]
WantedBy=graphical-session.target
```

Enable it:

```bash
systemctl --user daemon-reload && systemctl --user enable --now link-studio.service
```

Notes on this option:

- `Restart=on-failure` restarts the app after a crash. A restart drops the virtual camera, and
  clients may freeze or lose the device. Do not let a restart happen during a call.
- The app needs the Insta360 Link to be enumerated. If the camera is absent at login, Link Studio
  shows a "No Insta360 Link found" window and does not retry. Start the service after the camera
  is present, or start the app manually once it is connected.

## 5. Limits

- The virtual camera is only as stable as the app process. Do not restart or quit Link Studio
  during a call.
- The virtual camera supports up to 30 fps. Link Studio refuses higher frame rates.
- The virtual camera does not start if the preview has no frame yet. It also does not start
  with `--no-preview`, because no frames are produced.

## 6. Verify before relying on it

1. Start Link Studio (`link-studio --virtual-camera`).
2. Check that frames arrive. Either:
   - `ffplay -f v4l2 -i /dev/video20` (needs `ffmpeg`, which provides `ffplay`), or
   - `v4l2-ctl -d /dev/video20 --all`
3. Open Google Meet in a new browser session and check the camera menu for
   **Link Studio Virtual Camera**.

Pickup in Google Meet, Slack and Microsoft Teams is **to verify on your system**. It has not been
tested for this guide.

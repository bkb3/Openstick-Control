# OpenStick Control

A lightweight, zero-dependency web dashboard for **OpenStick (Qualcomm MSM8916)** 4G LTE USB modems (such as UZ801, UFI001C, and UFI003 running Debian/Ubuntu).

Built with a single standard-library Python 3 HTTP server and Alpine.js, it lets you manage cellular, Wi-Fi, Bluetooth, GPS, and USB OTG modes from any phone or desktop browser without installing heavy frameworks.


---


## Screenshots

<table>
  <tr>
    <td align="center" width="33%">
      <strong>USSD Dialer & Telemetry</strong><br>
      <img src="figs/ussd.png" alt="USSD Dialer" width="100%">
    </td>
    <td align="center" width="33%">
      <strong>Threaded SMS Inbox</strong><br>
      <img src="figs/sms.png" alt="SMS Threads" width="100%">
    </td>
    <td align="center" width="33%">
      <strong>Hardware (USB, BT, Wi-Fi, GPS)</strong><br>
      <img src="figs/hardware.png" alt="Hardware Controls" width="100%">
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <strong>USB Host Mode Confirmation</strong><br>
      <img src="figs/switch-host.png" alt="USB Host Warning" width="100%">
    </td>
    <td align="center" width="50%">
      <strong>Reboot & Power Off Modal</strong><br>
      <img src="figs/power-confirm.png" alt="Power Confirmation" width="100%">
    </td>
  </tr>
</table>


---

## Features

* **Live Modem & Hardware Telemetry**
  * Real-time operator detection, access technology (`LTE`, `HSPA+`), and signal bars.
  * Extended RF metrics (**RSRP/RSCP in dBm & SNR**), **Cell Tower CID/LAC**, **PMIC/Modem thermal sensors**, **BMS battery/USB voltage**, **IP address**, and **free RAM**.
* **Interactive USSD Dialer**
  * Full support for **multi-step (chained) USSD menus** with automatic session state detection (`Send USSD` vs. `Send Reply`) and one-tap session cancellation.
  * Built-in dialpad and customizable quick-dial chips (`*100#` etc, modify this in the `modem-ui.py` to your carrier.).
  * One-click **3G ↔ 4G** mode toggle in the top header for carriers where 4G LTE CSFB USSD fails.
* **Threaded SMS Inbox**
  * Groups incoming and outgoing SIM/modem messages into chat threads by sender.
  * Automatic background reply polling after sending an SMS, plus individual message deletion and **Clear All**.
* **Wi-Fi Client & Hotspot Management**
  * Toggle the built-in Wi-Fi `hotspot` on/off from the top bar.
  * Scan nearby 2.4 GHz networks, join with password show/hide, view/forget saved profiles, and receive an automatic confirmation warning before dropping an active hotspot.
* **Bluetooth Serial / GPS (`btmgmt` & `rfcomm`)**
  * Power the Bluetooth adapter on/off, scan, pair, trust, and bind SPP/NMEA devices to `/dev/rfcomm0`.
* **Modem GNSS & Phone GPS Streaming**
  * Enable/disable hardware modem GNSS (`NMEA` / `RAW` / `3GPP`) with satellite count and direct **Open Map** links.
  * **Stream Phone GPS** directly from your mobile browser over Wi-Fi (`/api/gps_push`) when indoors or using a dongle without a GPS antenna.
* **USB OTG Host / Gadget Switching**
  * Toggle between **USB Gadget** (RNDIS/ADB to PC) and **USB Host** mode (to power external USB devices like RTL-SDRs or audio cards) with live `lsusb` and ALSA card inspection.
* **Responsive UI & Power Controls**
  * **Dark / Light theme** toggle saved in `localStorage`.
  * Mobile bottom-navigation layout and a 2-row wide-screen grid for desktop browsers.
  * Safe **Reboot** and **Power Off** (`poweroff`) confirmation modal.

---

## Requirements

* **Hardware:** Qualcomm MSM8916 4G LTE USB Stick (OpenStick) running Debian/Ubuntu.
* **System Packages:** `python3`, `modemmanager` (`mmcli`), `network-manager` (`nmcli`), `bluez` (`bluetoothctl`, `btmgmt`, `rfcomm`), `usbutils` (`lsusb`), and `/usr/local/bin/usb-mode`.
OpenStick should have `usb-mode` on install, if it is missing, copy these to `/usr/local/bin/usb-mode` then `chmod +x` that file.
```
#!/bin/bash
# OpenStick USB Mode Manager
set -e

ROLE_FILE="/sys/devices/platform/soc@0/78d9000.usb/ci_hdrc.0/role"

case "$1" in
    host)
        echo "[+] Loading snd-usb-audio kernel module..."
        modprobe snd-usb-audio 2>/dev/null || true
        echo "[+] Switching USB controller to HOST mode..."
        echo host > "$ROLE_FILE"
        sleep 1
        echo "[+] Current USB Mode: $(cat $ROLE_FILE)"
        echo ""
        echo "--- Connected USB Devices (lsusb) ---"
        lsusb
        echo ""
        echo "--- ALSA Sound Cards ---"
        cat /proc/asound/cards 2>/dev/null || true
        ;;
    gadget|device)
        echo "[+] Switching USB controller to GADGET (device) mode..."
        echo gadget > "$ROLE_FILE"
        sleep 1
        echo "[+] Current USB Mode: $(cat $ROLE_FILE)"
        ;;
    status|"")
        echo "=== OpenStick USB & Audio Status ==="
        echo "Current USB Mode: $(cat $ROLE_FILE 2>/dev/null || echo 'unknown')"
        echo ""
        echo "--- Connected USB Devices ---"
        lsusb 2>/dev/null || echo "(USB host inactive or no devices attached)"
        echo ""
        echo "--- ALSA Playback Devices ---"
        aplay -l 2>/dev/null || echo "(None)"
        echo ""
        echo "--- ALSA Capture Devices ---"
        arecord -l 2>/dev/null || echo "(None)"
        ;;
    *)
        echo "Usage: $0 [host|gadget|status]"
        exit 1
        ;;
esac
```


* **Python Dependencies:** None (uses Python 3 standard library only) + local `alpine.min.js`.

---

## Quick Installation

1. **Create the project directory and download Alpine.js:**
   ```bash
   mkdir -p ~/ussd_web && cd ~/ussd_web
   wget -O alpine.min.js https://cdn.jsdelivr.net/npm/alpinejs@3.x.x/dist/cdn.min.js
   ```

2. **Save `modem-ui.py` inside `~/ussd_web`**, then create the `systemd` service:
   ```bash
   sudo tee /etc/systemd/system/modem-ui.service > /dev/null << 'EOF'
   [Unit]
   Description=OpenStick Modem Web UI
   After=ModemManager.service NetworkManager.service

   [Service]
   WorkingDirectory=/home/user/ussd_web
   ExecStartPre=-/usr/bin/mmcli -m any --set-allowed-modes=4g --set-preferred-mode=none
   ExecStart=/usr/bin/python3 /home/user/ussd_web/modem-ui.py
   Restart=always
   RestartSec=3

   [Install]
   WantedBy=multi-user.target
   EOF
   ```
   *(If your username is not `user`, update `WorkingDirectory` and `ExecStart` paths accordingly).*

3. **Enable and start the service on boot:**
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now modem-ui.service
   ```

4. **Open in your browser:**
   Visit `http://<openstick-ip>:8088` (for example, `http://192.168.68.1:8088` over USB RNDIS or `http://10.42.0.1:8088` over the Wi-Fi hotspot).

---

## Troubleshooting

* **USSD returns `NoNetworkFound` or `Terminated by network`:**
  Some carriers fail to fall back from 4G LTE to 3G (CSFB) for USSD, or lock the RF front-end while GNSS is active. Disable **Modem GNSS**, tap **`Net: 4G ⇄`** in the top bar to switch to **3G**, dial your USSD code, and switch back to **4G** afterward.
* **Single Wi-Fi Radio Behavior:**
  The MSM8916 Wi-Fi chip operates on a single 2.4 GHz radio (`wlan0`). Connecting to an external Wi-Fi network automatically disables the `hotspot` profile (and restores it if the connection fails). Keep USB RNDIS (`192.168.68.1`) handy if switching networks remotely.
* **Preventing Read-Only Filesystem Remounts:**
  Powering Wi-Fi, LTE, Bluetooth, and USB Host simultaneously can cause voltage dips on weak USB ports, prompting the kernel to remount `/` as read-only. Use a reliable 5V power source, move `systemd-journald` logs to RAM (`Storage=volatile`), and always use **⏻ Power → Power Off** before unplugging.

# WiFi X-Ray

<p align="center">
  <img src="docs/overview.png" alt="WiFi X-Ray Dashboard" width="900">
</p>

<p align="center">
  <strong>See your Wi-Fi. Understand your network. Find what is slowing it down.</strong>
</p>

<p align="center">
  A read-only Wi-Fi diagnostics and network analysis tool that turns your local wireless network into an interactive 3D "X-Ray".
</p>

<p align="center">
  <a href="#features">Features</a> •
  <a href="#how-it-works">How It Works</a> •
  <a href="#installation">Installation</a> •
  <a href="#usage">Usage</a> •
  <a href="#privacy--security">Privacy</a> •
  <a href="#roadmap">Roadmap</a>
</p>

---

## 📡 What is WiFi X-Ray?

**WiFi X-Ray** is a Wi-Fi diagnostics tool designed to answer a simple question:

> **"What is actually happening on my Wi-Fi?"**

Instead of presenting users with a wall of technical network information, WiFi X-Ray turns the results of a Wi-Fi scan into a visual, interactive report.

It helps you understand:

- What devices are visible on your local network
- Which devices your router remembers
- Which nearby Wi-Fi networks are competing for the same channels
- How crowded your 2.4 GHz and 5 GHz spectrum is
- What channel your router is using
- How wide your wireless channel is
- How fast your internet connection actually performs
- How much latency appears when the connection is under load
- What may be affecting your Wi-Fi experience
- What practical changes may improve the network

The result is presented as a single interactive HTML page containing a **3D visualization, network information, channel analysis, performance measurements, health scoring, and recommendations**.

---

## 🎯 Why WiFi X-Ray?

Wi-Fi problems are often difficult to understand.

A connection can appear "connected" while still suffering from:

- High latency
- Poor signal
- Channel congestion
- Neighbouring access-point overlap
- Weak wireless configuration
- Slow internet service
- Network devices that are difficult to identify

Traditional network tools can provide useful information, but they often require users to understand concepts such as:

- BSSID
- RSSI
- Channels
- Channel width
- PHY/link rate
- IP addresses
- MAC addresses
- Packet latency
- Network overlap

WiFi X-Ray attempts to turn that information into something easier to understand.

The goal is not to replace professional network-analysis tools.

The goal is to provide a **clear first-level diagnostic view of a home Wi-Fi network**.

---

# ✨ Features

## 🛰️ Interactive 3D Wi-Fi X-Ray

The main report presents the network as an interactive 3D visualization.

The visualization can show:

- Your router at the center
- Devices around the router
- 5 GHz devices on one layer
- 2.4 GHz devices on another layer
- Nearby Wi-Fi networks as surrounding domes
- Different visual states based on network conditions

This makes the network easier to understand visually instead of relying only on tables.

---

## 📱 Device Discovery

WiFi X-Ray can search for devices visible on the local network.

Depending on what the operating system and network allow it to see, the report can contain:

- Device addresses
- Device names when available
- Band information
- Link speed
- Devices currently responding
- Devices previously known by the router

The tool deliberately does **not** claim that every device will always be discovered.

For example, sleeping phones and devices that do not respond to network requests may not appear during an active network scan.

---

## 🏠 Router Device List Integration

WiFi X-Ray supports an optional workflow where the user copies the connected-device list from their own router.

This can provide additional information that a local network scan may not be able to determine.

For example:

```text
Device
IP address
MAC address
Online/offline state
Band
Router-provided name
```

The copied information is processed locally.

### Important

WiFi X-Ray does **not** ask for or handle your router password.

You log into your router yourself.

You then copy the device list and provide the copied information to the workflow.

---

# 📶 Nearby Wi-Fi Network Analysis

WiFi X-Ray examines nearby wireless networks and analyzes how they relate to the channel being used by your network.

The report can show:

- Nearby SSIDs when available
- BSSID information
- Signal strength
- Wireless band
- Channel
- Security information
- Channel overlap
- Relative interference level

This helps answer:

> **"Are nearby Wi-Fi networks competing with mine?"**

---

# 📊 Channel Analysis

WiFi X-Ray generates channel-spectrum information for:

- 2.4 GHz
- 5 GHz

The report can identify overlapping networks and indicate when a clearer channel exists.

The goal is not to automatically change your router configuration.

Instead, the report explains what may be worth changing.

You remain in control of the router.

---

# 📡 Signal & Interference Analysis

Nearby networks are categorized according to their observed signal strength.

The project uses the following general interpretation:

| Signal | Interpretation |
|---|---|
| −70 dBm or stronger | Loud |
| −70 to −82 dBm | Quieter but potentially relevant |
| Below −82 dBm | Faint |

The interference calculation is based on overlapping networks.

The scoring system uses:

- **3 points** for each loud overlapping network
- **1 point** for each quieter overlapping network
- **0 points** for faint networks

The resulting interference level is categorized as:

- None
- Low
- Medium
- High

### Important limitation

Signal strength alone does not tell us how busy a neighbouring network actually is.

A strong but mostly idle network may have little practical impact, while another network with weaker signal could be heavily active.

WiFi X-Ray therefore treats this as an **interference estimate**, not a direct measurement of channel utilization.

---

# 🚀 Internet Performance

WiFi X-Ray can measure internet performance using a speed-test workflow.

The report can include:

- Download speed
- Upload speed
- Ping while idle
- Ping while the connection is busy

On macOS, the project can use Apple's `networkQuality`.

On other supported platforms, it can use a download/upload test against Cloudflare's speed-test endpoint.

This allows WiFi X-Ray to distinguish between:

```text
Good connection speed
```

and:

```text
Good speed + poor latency under load
```

That distinction can be important when diagnosing:

- Video-call problems
- Gaming latency
- Streaming interruptions
- Slow web response
- Buffering
- General network responsiveness

---

# ⏱️ Latency & Lag Analysis

WiFi X-Ray measures latency under different conditions.

It can compare:

```text
Idle latency
        ↓
Latency while the connection is busy
```

A large increase can indicate that the connection experiences significant delay under load.

This provides a more useful picture than simply looking at download speed.

---

# ❤️ Wi-Fi Health Score

The report generates a Wi-Fi health score.

The score starts from:

```text
100
```

and can lose points based on factors such as:

- Wireless interference
- Latency under load
- Weak signal
- Weak security
- Internet speed significantly below the expected plan speed

The health score is intended as a **summary indicator**.

It is not an industry-standard measurement.

For that reason, a score such as:

```text
82 / 100
```

should be interpreted as:

> "WiFi X-Ray considers this network reasonably healthy based on the measurements it collected."

It should not be interpreted as an official network certification.

---

# 🧠 Plain-Language Diagnosis

One of the core goals of WiFi X-Ray is to convert technical measurements into practical findings.

Instead of simply reporting:

```text
Channel: 6
RSSI: -68 dBm
Interference: 4
```

the report can explain what those measurements mean and what the user may want to investigate.

The page provides:

- Findings
- Explanations
- Suggested actions
- Information about limitations

The tool does **not** automatically make router changes.

---

# 🔐 Privacy Mode

WiFi X-Ray includes a privacy mode designed for screenshots and demonstrations.

Press:

```text
P
```

to hide sensitive network information in the page.

This is useful when:

- Sharing screenshots
- Recording demonstrations
- Creating documentation
- Showing the dashboard publicly
- Posting results online

You can also use the privacy query parameter:

```text
?privacy
```

---

# 🔒 Privacy & Security

WiFi X-Ray is designed as a local diagnostic workflow.

The scan runs on the user's computer.

The generated report remains on the user's machine.

The project documentation specifies that network information such as:

- Device names
- Addresses
- Scan results

is not sent to a remote server by WiFi X-Ray.

The internet is used for specific functionality such as:

1. Internet speed testing
2. Downloading the public hardware-manufacturer list
3. Loading fonts and the Three.js library when the report is opened

The hardware-manufacturer list is cached locally.

---

# 🛡️ Read-Only by Design

WiFi X-Ray is a **diagnostic tool**, not a router-management tool.

It does not:

- Change your Wi-Fi password
- Change your SSID
- Modify router settings
- Restart your router
- Change firmware
- Modify wireless channels
- Modify channel width
- Change security settings

Instead, it tells you what you may want to investigate.

You make the changes yourself.

This keeps the diagnostic workflow intentionally low-risk.

---

# ⚠️ Responsible Network Scanning

WiFi X-Ray is intended for networks that you own or are authorized to operate.

Only scan:

- Your home network
- A network you administer
- A network where you have explicit permission to perform diagnostics

Do not use the tool to investigate networks belonging to:

- Neighbours
- Schools
- Colleges
- Offices
- Hotels
- Cafés
- Public networks

without authorization.

WiFi X-Ray is designed for **network diagnostics and troubleshooting**, not unauthorized access.

---

# 🧩 How It Works

At a high level, the workflow looks like this:

```text
┌─────────────────────────┐
│      User asks a        │
│      Wi-Fi question     │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│   Local Wi-Fi Scan      │
│                         │
│ • Wi-Fi information     │
│ • Nearby networks       │
│ • Devices               │
│ • Router information    │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│   Network Analysis      │
│                         │
│ • Channel overlap       │
│ • Signal analysis       │
│ • Latency               │
│ • Speed                 │
│ • Health score          │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│   Report Generation     │
│                         │
│   Interactive HTML      │
└────────────┬────────────┘
             │
             ▼
┌─────────────────────────┐
│     WiFi X-Ray          │
│       Dashboard         │
└─────────────────────────┘
```

---

# 🏗️ Architecture

The project separates the diagnostic engine from the presentation layer.

The primary engine is:

```text
wifi-xray/scripts/wifixray.py
```

The interactive page template is:

```text
wifi-xray/assets/template.html
```

The workflow can be summarized as:

```text
Operating System
       │
       ├── Wi-Fi information
       ├── Nearby networks
       ├── Local network
       └── Performance
              │
              ▼
       WiFi X-Ray Engine
              │
              ├── Measurements
              ├── Calculations
              ├── Ratings
              └── Findings
              │
              ▼
       Interactive HTML
              │
              ▼
       Browser Dashboard
```

---

# 📁 Project Structure

The project is organized around the WiFi X-Ray skill and its diagnostic engine.

A simplified structure is:

```text
wifi-xray/
│
├── SKILL.md
│
├── scripts/
│   └── wifixray.py
│
├── assets/
│   └── template.html
│
├── references/
│   ├── data-format.md
│   └── router-read.md
│
└── ...
```

The generated diagnostic report is kept separately from the source project.

For example:

```text
wifi-xray-report/
│
├── scan.json
├── router-page.txt
├── router.json
├── report.json
├── wifi-xray.html
├── check.png
└── raw/
```

---

# 💻 Requirements

## Operating System

The project documentation currently covers:

- macOS
- Windows

Linux is **not currently supported** by the documented workflow.

---

## Python

Python:

```text
3.9+
```

is required.

The core workflow is designed to use Python without requiring a large collection of third-party packages.

---

## Claude Code

The project is designed to work with:

- Claude Code in a terminal
- Claude Code through the desktop application's Code tab

The scan needs to run on the user's actual computer.

A cloud sandbox or unrelated virtual machine cannot see the user's physical home network in the same way.

---

# 🍎 macOS

macOS has some special requirements.

The project recommends Apple's system Python:

```bash
/usr/bin/python3
```

This is important because macOS can restrict local-network access for other Python installations.

If macOS asks whether the terminal application may find devices on the local network, allow it when performing diagnostics on your own network.

---

# 🪟 Windows

Windows uses the documented `netsh` output for wireless information.

The current project documentation notes that the Windows scanner was written from the documented output but had not yet been run on a real PC during the original project testing.

Windows support should therefore be considered subject to platform-specific differences.

---

# 📦 Installation

Clone the project:

```bash
git clone https://github.com/ashmitmittal/wifi-xray-skill.git
```

Create the Claude skills directory:

```bash
mkdir -p ~/.claude/skills
```

Copy the skill:

```bash
cp -r wifi-xray-skill/wifi-xray ~/.claude/skills/
```

After installation, the skill can be used through Claude Code.

---

# ▶️ Usage

Once installed, you can ask Claude Code questions in normal language.

For example:

```text
Who is on my Wi-Fi?
```

or:

```text
Is my neighbour's router interfering with my Wi-Fi?
```

or:

```text
Scan my network and tell me why my Wi-Fi is slow.
```

The workflow performs the scan, generates the report, and opens the result.

---

# 🔍 Run a Scan

The main scan command is:

```bash
PY <skill>/scripts/wifixray.py scan --out wifi-xray-report
```

The scan performs the measurements required for the report.

A normal scan can take approximately a minute, including the speed-test portion.

---

# 🌐 Build the Dashboard

After scanning:

```bash
PY <skill>/scripts/wifixray.py build --out wifi-xray-report --open
```

This generates the interactive HTML page and opens it in the browser.

---

# 🧪 Demo Mode

WiFi X-Ray includes a demo workflow that uses a made-up network.

This is useful when you want to see the dashboard without scanning your real network.

Run:

```bash
python3 ~/.claude/skills/wifi-xray/scripts/wifixray.py demo --open
```

Demo mode is useful for:

- Presentations
- Development
- UI testing
- Documentation
- Learning the interface

---

# ⚡ Optional Scan Controls

The scan supports options for reducing the amount of work performed.

### Skip speed test

```bash
--no-speed
```

This can be useful on metered connections.

### Skip device discovery

```bash
--no-devices
```

This avoids the local-device ping workflow.

### Larger networks

The engine normally avoids scanning networks that appear larger than a typical home network.

A larger-network scan can be explicitly enabled using:

```bash
--big-network
```

Only use this on a network you are authorized to administer.

---

# 📈 Optional Internet Plan Information

If the user's internet plan speed is known, the report can use it when calculating performance context.

For example:

```bash
--plan 300
```

This represents a 300 Mbps plan.

---

# 🧪 Validation

The project can optionally generate a screenshot to verify that the dashboard rendered correctly.

For example:

```bash
PY <skill>/scripts/wifixray.py check --out wifi-xray-report
```

This creates:

```text
check.png
```

when a compatible Chrome-family browser is available.

---

# 📋 Router Device Workflow

WiFi X-Ray can optionally enrich the device information using the router's own connected-device page.

The basic workflow is:

```text
Open router page
       ↓
Log in locally
       ↓
Open connected devices
       ↓
Select the device list
       ↓
Copy
       ↓
Return to WiFi X-Ray
       ↓
Process copied information
       ↓
Build updated report
```

The user enters the router password directly into their own browser.

WiFi X-Ray does not need the password.

---

# 🧾 Processing the Router Device List

After copying the router's device list:

```bash
PY <skill>/scripts/wifixray.py clip --out wifi-xray-report
```

The workflow can produce:

```text
router-page.txt
router.json
```

The generated JSON can then be reviewed before rebuilding the dashboard.

This is intentionally designed as a two-stage process because router interfaces vary significantly between manufacturers and models.

---

# 📊 Scan-Only vs Router-Enriched Results

| Capability | Scan Only | Router Device List |
|---|---:|---:|
| Wi-Fi link information | ✅ | ✅ |
| Internet speed | ✅ | ✅ |
| Latency | ✅ | ✅ |
| Nearby networks | ✅ | ✅ |
| Channel overlap | ✅ | ✅ |
| Device discovery | ✅ | ✅ |
| Router-known devices | ❌ | ✅ |
| Device names | Limited | Better |
| Historical router devices | ❌ | ✅ |
| Router model | Limited | When reported |
| Public IP | Limited | When reported |

The exact information available depends on the operating system and router.

---

# 🧮 Health Score

The health score is designed to provide a quick overview.

Conceptually:

```text
Health Score
     │
     ├── Interference
     ├── Latency under load
     ├── Signal quality
     ├── Security
     └── Internet performance
```

The project starts the score at:

```text
100
```

and subtracts points based on observed conditions.

The exact thresholds are documented in:

```text
references/data-format.md
```

The score is proprietary to this project and should not be treated as an industry standard.

---

# 📡 Understanding Interference

Wi-Fi devices share radio spectrum.

When multiple networks operate on overlapping channels, devices may have to wait before transmitting.

WiFi X-Ray estimates this situation using observed neighbouring networks.

The tool considers:

```text
Signal strength
+
Channel overlap
```

to estimate interference.

It does **not** directly measure the amount of traffic generated by every neighbouring network.

Therefore:

```text
Strong signal ≠ automatically high traffic
```

and:

```text
Weak signal ≠ automatically no impact
```

The report should be interpreted as a diagnostic estimate.

---

# 🍎 macOS Limitations

macOS can restrict what command-line tools can learn about nearby wireless networks.

In particular, the project documentation notes that macOS may hide Wi-Fi network names from command-line tools.

As a result, neighbouring networks may sometimes be identified primarily through:

- Channel
- Signal strength

rather than their SSID.

Mesh systems and extenders can also make interpretation more complicated because multiple access points may appear as separate networks.

---

# 📱 Device Discovery Limitations

Local device discovery is not guaranteed to find every device.

Some devices:

- Sleep
- Ignore network requests
- Use firewall rules
- Temporarily disconnect
- Do not respond to the discovery method

Therefore:

> **A device missing from the scan does not necessarily mean the device is not connected.**

The router's own device list can provide additional information.

---

# 📶 Router Information Limitations

Not every router exposes the same information.

Some routers provide:

- Device name
- IP address
- MAC address
- Band
- Link speed
- Online status

Others provide only a subset.

WiFi X-Ray therefore treats router-page information as input that may require validation.

---

# 🔐 Security Considerations

WiFi X-Ray is designed to be read-only.

It does not attempt to:

- Crack Wi-Fi passwords
- Bypass authentication
- Exploit routers
- Modify router firmware
- Change router settings
- Deauthenticate clients
- Attack neighbouring networks

The project is intended for **diagnostics, visibility and troubleshooting**.

---

# 🕵️ What WiFi X-Ray Cannot Tell You

The tool provides network observations, not human identity.

For example, if the scan discovers:

```text
192.168.1.24
```

it cannot automatically conclude:

```text
"Devashish's phone"
```

unless that identity is provided by the router or user.

Likewise, a device that you do not recognize should not automatically be considered malicious.

The correct interpretation is:

> **"This is a device I cannot currently identify."**

---

# 🔧 Troubleshooting

## No devices appear

Possible reasons include:

- macOS local-network permissions
- Firewall restrictions
- Sleeping devices
- Devices not responding to network requests
- Unsupported network topology

On macOS, verify that the Python process and terminal have local-network permission.

---

## Wi-Fi names are missing on macOS

This can be a platform limitation.

The scanner may still use:

- Channel
- Signal
- Other available wireless information

to analyze nearby networks.

---

## Speed test is not available

The speed test requires internet access.

You can also skip it:

```bash
--no-speed
```

---

## The network is considered too large

The engine may skip device discovery if it determines that the network is larger than a typical home network.

If you are the authorized administrator of that network, you can explicitly use:

```bash
--big-network
```

---

# 🧪 Development

The project is intentionally lightweight.

The core engine is implemented in Python and generates an HTML report.

The design avoids requiring a heavy desktop application.

The main components are:

```text
Python
   │
   ├── Network measurements
   ├── Analysis
   ├── Scoring
   └── Report generation
             │
             ▼
        HTML + JavaScript
             │
             ▼
          Browser
```

---

# 🎨 Frontend

The report is generated as a single HTML page.

The visualization uses:

- HTML
- CSS
- JavaScript
- Three.js

The page includes:

- 3D network visualization
- Device information
- Channel spectrum
- Performance metrics
- Findings
- Recommendations
- Privacy mode

---

# 📚 Documentation

The project includes supporting documentation describing:

```text
references/data-format.md
```

and:

```text
references/router-read.md
```

These documents define the data format, thresholds, and router-page reading workflow used by the diagnostic engine.

---

# 🗺️ Roadmap

Possible future improvements include:

- [ ] Improved Windows validation
- [ ] Linux support
- [ ] More router models
- [ ] Better device identification
- [ ] Improved Wi-Fi 6/6E/7 visibility
- [ ] Better channel analysis
- [ ] Historical scan comparison
- [ ] Exportable diagnostic reports
- [ ] More detailed signal analysis
- [ ] Additional network-health metrics
- [ ] Improved dashboard customization
- [ ] More platform-specific network collectors

Roadmap items may change as the project evolves.

---

# 🤝 Contributing

Contributions are welcome.

If you want to improve WiFi X-Ray:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test the diagnostic workflow
5. Update documentation where necessary
6. Open a pull request

Example:

```bash
git checkout -b feature/improved-windows-scan
```

Keep changes focused and avoid introducing unnecessary dependencies.

---

# 🧑‍💻 Development Principles

WiFi X-Ray follows a few core principles:

### 1. Keep it lightweight

The project should remain practical to run on ordinary computers.

### 2. Prefer native capabilities

Use operating-system networking information where practical.

### 3. Read-only diagnostics

The tool should observe and explain rather than automatically modify network infrastructure.

### 4. Explain technical information clearly

The user should understand what the measurements mean.

### 5. Respect privacy

Network information should remain local whenever possible.

### 6. Avoid unnecessary complexity

The project is intended to be useful without requiring a large software stack.

---

# 🔏 Privacy Checklist

Before sharing a generated report publicly, remember that it can contain sensitive information such as:

- Device names
- IP addresses
- Hardware addresses
- Public IP address
- Network information

Do **not** upload raw diagnostic reports to a public repository.

For screenshots or demonstrations, use:

```text
Privacy Mode
```

by pressing:

```text
P
```

---

# 📁 Generated Report Files

A typical report directory may contain:

```text
wifi-xray-report/
├── scan.json
├── router-page.txt
├── router.json
├── report.json
├── wifi-xray.html
├── check.png
└── raw/
```

These files may contain network-specific information.

Treat them as private diagnostic data.

---

# ⚠️ Known Limitations

WiFi X-Ray is intentionally transparent about its limitations.

### Network visibility

A local scan cannot guarantee visibility of every device.

### macOS restrictions

macOS may restrict command-line access to nearby wireless information.

### Router compatibility

Router-page parsing depends on how each router exposes its device list.

### Interference estimation

The tool estimates interference based on overlapping networks and signal strength. It does not directly measure how busy another network is.

### Speed

A speed test measures current internet performance. It cannot guarantee what the connection will perform like later.

### Health score

The health score is a project-specific summary and is not an industry standard.

---

# 🌐 Supported Workflow

The primary workflow is:

```text
Ask
 ↓
Scan
 ↓
Analyze
 ↓
Build
 ↓
Open Dashboard
 ↓
Understand
 ↓
Optionally enrich with router data
 ↓
Rebuild
```

This keeps the interaction simple while still providing detailed diagnostics.

---

# 📸 Screenshots

## Main Dashboard

![WiFi X-Ray Dashboard](docs/overview.png)

More screenshots can be added here as the project UI evolves.

Example:

```text
docs/
├── overview.png
├── dashboard.png
├── devices.png
└── channels.png
```

---

# 🧭 Example Questions

WiFi X-Ray is designed around natural-language questions such as:

```text
Who is on my Wi-Fi?
```

```text
Why is my Wi-Fi slow?
```

```text
Is my neighbour's Wi-Fi interfering with mine?
```

```text
Which Wi-Fi channel should I use?
```

```text
Scan my network.
```

```text
Check my router.
```

```text
Why are my video calls lagging?
```

The system translates these questions into the appropriate diagnostic workflow.

---

# 🧪 Example Result

A typical result may look conceptually like:

```text
Wi-Fi X-Ray: 73/100

On your Wi-Fi:
7 devices

Neighbour interference:
2.4 GHz — Medium
5 GHz — Low

Speed:
204 Mbps download
132 Mbps upload

Latency:
11 ms idle
200 ms under load

Recommendation:
Consider changing the 2.4 GHz channel.
```

The actual values depend entirely on the network being scanned.

---

# 📜 License

WiFi X-Ray is released under the **MIT License**.

See:

```text
LICENSE
```

for the complete license text.

---

# 🙏 Credits

WiFi X-Ray uses and/or references the following projects and resources:

### Three.js

Used for the interactive 3D visualization.

https://threejs.org/

### Wireshark Manufacturer Database

Used for hardware-manufacturer identification.

https://www.wireshark.org/

### Fonts

The project uses:

- Chakra Petch
- JetBrains Mono

from Google Fonts.

---

# ⚖️ Disclaimer

WiFi X-Ray is provided for legitimate network diagnostics, troubleshooting, education, and authorized network administration.

You are responsible for ensuring that you have permission to scan and analyze the network you use the software on.

The developers are not responsible for misuse of the software.

---

# ⭐ Support the Project

If WiFi X-Ray helps you understand or troubleshoot your network:

- ⭐ Star the repository
- 🐛 Report bugs
- 💡 Suggest improvements
- 🔧 Submit pull requests
- 📖 Improve the documentation

Every contribution helps improve the project.

---

# 🚀 Project Status

WiFi X-Ray is an evolving project.

The current implementation has been developed and tested on macOS with Claude Code on a home network using a TP-Link Archer C6.

Windows support exists in the project workflow, but the original documentation notes that the Windows scanner had not yet been validated on a real PC.

Linux is not currently supported by the documented workflow.

---

<p align="center">

<strong>WiFi X-Ray</strong><br>
See your Wi-Fi. Understand your network.

</p>

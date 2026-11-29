# WiFi X-Ray

> **See your Wi-Fi. Understand your network. Find what is slowing it down.**

**WiFi X-Ray** is a lightweight, read-only Wi-Fi diagnostics and network analysis tool designed to help users understand what is happening on their wireless network.

It collects useful Wi-Fi, network, performance, and device information from the local system and turns the results into a clear diagnostic report with technical details, health scoring, analysis, findings, and practical recommendations.

The project is intentionally designed to remain **lightweight, local, transparent, and easy to use**.

It does not attempt to break into networks, modify routers, crack passwords, deauthenticate clients, or exploit network infrastructure.

---

## 📡 What is WiFi X-Ray?

Wi-Fi problems are often difficult to diagnose.

A device may show that it is connected to Wi-Fi while the actual experience is still poor.

For example:

- Web pages may load slowly.
- Video calls may freeze.
- Online games may experience high latency.
- Streaming may buffer.
- The signal may be weak.
- Several nearby networks may overlap on the same channel.
- Internet speed may be lower than expected.
- Latency may increase significantly when the connection is under load.
- Some devices on the local network may be difficult to identify.

WiFi X-Ray brings these different measurements together into one diagnostic workflow.

Instead of looking at isolated values such as:

```text
RSSI: -68 dBm
Channel: 6
Latency: 18 ms
Packet Loss: 0%
Download: 214 Mbps
```

the tool attempts to explain what those values mean in the context of the network.

The goal is simple:

> **Measure → Analyze → Explain → Recommend**

---

# 🎯 Why WiFi X-Ray?

Traditional network tools are powerful, but many of them expose raw technical information without explaining the practical meaning behind it.

WiFi X-Ray focuses on the first-level diagnostic experience.

It can help answer questions such as:

```text
Why is my Wi-Fi slow?

Is my signal weak?

Are nearby Wi-Fi networks interfering with mine?

Which channel is my network using?

Are there overlapping networks around me?

What devices are visible on my local network?

How much latency does my connection have?

Does latency increase when the connection is busy?

How fast is my internet connection actually performing?

How healthy is my Wi-Fi connection overall?

What should I investigate or change?
```

The project does not try to replace professional network-analysis platforms.

Instead, it provides a practical starting point for understanding a home or authorized network.

---

# ✨ Features

WiFi X-Ray combines multiple diagnostic capabilities into one workflow.

## 📶 Current Wi-Fi Information

The tool can collect information about the Wi-Fi connection currently being used by the computer.

Depending on the operating system and available system information, this can include:

- SSID
- BSSID
- Signal strength
- Wireless band
- Channel
- Channel width
- Link speed
- PHY information
- Security information
- Network interface
- Local IP address
- Subnet information
- Default gateway

This information provides the baseline for the rest of the diagnostic process.

---

# 🛰️ Nearby Wi-Fi Network Analysis

WiFi X-Ray can inspect nearby wireless networks and analyze their relationship with the current Wi-Fi connection.

Depending on platform capabilities, the scan may provide:

- SSID
- BSSID
- Signal strength
- Wireless band
- Channel
- Security information
- Relative signal level
- Channel overlap
- Estimated interference

This makes it possible to understand whether multiple wireless networks are competing for overlapping radio channels.

---

# 📊 Channel Analysis

Wireless networks share radio spectrum.

When multiple access points use overlapping channels, they can potentially affect wireless performance.

WiFi X-Ray analyzes observed nearby networks and attempts to determine:

- Which channels are being used.
- How many networks are present.
- Which networks overlap.
- How strong those neighbouring networks appear.
- Whether another channel may provide a cleaner environment.

The tool does not automatically modify the router.

Instead, it provides information that can help the user decide whether a router configuration change is worth investigating.

---

# 📡 Signal & Interference Analysis

WiFi X-Ray uses observed signal strength and channel overlap to estimate potential interference.

A general interpretation used by the project is:

| Signal | Interpretation |
|---|---|
| −70 dBm or stronger | Loud |
| −70 to −82 dBm | Quieter but potentially relevant |
| Below −82 dBm | Faint |

The interference calculation considers overlapping networks.

The project uses:

```text
3 points → loud overlapping network

1 point → quieter overlapping network

0 points → faint network
```

The resulting estimate can be categorized as:

- None
- Low
- Medium
- High

### Important

This is an **interference estimate**, not a direct measurement of how busy another network actually is.

A strong neighbouring signal does not automatically mean that the network is transmitting heavily.

Similarly, a weaker signal does not automatically mean that it has zero impact.

WiFi X-Ray therefore combines signal strength with channel overlap rather than treating signal strength alone as proof of interference.

---

# 📱 Local Device Discovery

WiFi X-Ray can attempt to discover devices visible on the local network.

Depending on operating-system behavior and network configuration, the result may include:

- IP address
- MAC address
- Device name
- Reverse DNS information
- Response status
- Network information
- Available vendor information

The discovery workflow is intentionally lightweight.

It does not create a separate process for every address.

Instead, it uses a controlled discovery approach and then examines available local network information such as the ARP table and reverse DNS.

---

# 🏠 Router Device Information

WiFi X-Ray can optionally use information from the user's own router device list.

This can provide additional information that a local network scan may not discover.

For example:

```text
Device
IP Address
MAC Address
Online/Offline State
Band
Link Speed
Router-provided Name
```

Router information can be useful because routers may know about devices that are:

- Sleeping
- Temporarily inactive
- Not responding to probes
- Using firewall rules
- Not visible through the local discovery workflow

WiFi X-Ray does not require the router password.

The user logs into their router directly and can provide the relevant device information to the workflow.

---

# 🚀 Internet Performance Testing

WiFi X-Ray can measure current internet performance.

Depending on the platform and implementation, this can include:

- Download speed
- Upload speed
- Idle latency
- Latency during network load
- Performance relative to an expected plan speed

On supported systems, the project can use platform-native network quality functionality.

Other supported workflows can use an internet speed-test endpoint.

The purpose is not simply to display a speed number.

The tool attempts to connect speed with actual network responsiveness.

For example:

```text
Good download speed
+
High latency under load
```

can indicate a very different user experience from:

```text
Good download speed
+
Low latency under load
```

This distinction is especially relevant for:

- Gaming
- Video calls
- Streaming
- Remote work
- Web browsing
- Interactive applications

---

# ⏱️ Latency Analysis

Latency is one of the most important characteristics of a network.

WiFi X-Ray can measure latency to:

- The local router
- An external internet endpoint

The tool can compare network behavior under different conditions.

For example:

```text
Idle latency
      ↓
Network becomes busy
      ↓
Latency measured again
      ↓
Difference analyzed
```

A large increase in latency while the connection is busy can indicate that the network experiences significant delay under load.

This can help identify problems that a traditional download-speed measurement may not reveal.

---

# 📉 Packet Loss

Packet loss can negatively affect:

- Gaming
- Voice communication
- Video calls
- Remote desktop
- Streaming
- TCP performance
- General network responsiveness

WiFi X-Ray can incorporate packet-loss information into the overall network assessment.

A connection with excellent signal and high bandwidth can still provide a poor experience if packets are consistently being lost.

---

# ❤️ Wi-Fi Health Score

WiFi X-Ray generates an overall health score intended to summarize the collected measurements.

The score is represented on a:

```text
0–100
```

scale.

The scoring model considers multiple areas of network performance.

The project uses weighted factors such as:

| Metric | Weight |
|---|---:|
| Signal | 20 |
| Internet Speed | 20 |
| Packet Loss | 15 |
| Channel Conditions | 15 |
| Latency | 10 |
| Lag Under Load | 10 |
| Security | 10 |

The exact score depends on which measurements are available during the diagnostic run.

A partial scan can still produce a score, while indicating that some measurements were unavailable.

### Score interpretation

| Score | Interpretation |
|---:|---|
| 90–100 | Excellent |
| 75–89 | Good |
| 60–74 | Fair |
| 40–59 | Poor |
| Below 40 | Bad |

The health score is a **project-specific summary indicator**.

It is not an industry-standard certification or official Wi-Fi rating.

For example:

```text
82 / 100
```

means that WiFi X-Ray considers the observed network reasonably healthy based on the measurements collected.

---

# 🧠 Plain-Language Diagnosis

Technical measurements are useful, but raw measurements are not always easy to understand.

WiFi X-Ray attempts to convert measurements into practical findings.

Instead of only showing:

```text
Channel: 6
RSSI: -68 dBm
Interference: Medium
Latency: 14 ms
```

the report can explain the situation in a more understandable way.

The diagnostic output can include:

- Findings
- Explanations
- Recommendations
- Severity/context
- Relevant limitations

The objective is to help users understand:

```text
What was measured?
        ↓
What does it mean?
        ↓
Why might it matter?
        ↓
What should I investigate?
```

The tool does not automatically change router settings.

---

# 🧪 Read-Only Design

WiFi X-Ray is intentionally designed as a **read-only diagnostic tool**.

It does not:

- Change Wi-Fi passwords
- Change SSIDs
- Modify router settings
- Restart routers
- Modify firmware
- Change wireless channels
- Change channel width
- Change security configuration
- Crack Wi-Fi passwords
- Deauthenticate clients
- Inject packets
- Exploit routers
- Collect credentials

The tool observes network conditions and explains them.

The user remains responsible for deciding whether any network configuration change should be made.

---

# 🔐 Privacy & Security

WiFi X-Ray is designed around local diagnostics.

The primary scan runs on the user's computer.

Generated reports are intended to remain local unless the user deliberately shares them.

Network information can include sensitive information such as:

- SSIDs
- Device names
- IP addresses
- MAC addresses
- Public IP information
- Router information
- Network topology details
- Scan results

Because of this, diagnostic reports should be treated as private information.

Do not upload raw reports containing real network information to a public repository.

---

# 🌐 Internet Connections Used by the Tool

Although the diagnostic workflow is local, some functionality may require internet access.

Depending on enabled features, internet communication can be used for:

### Speed testing

The internet speed workflow requires access to the configured speed-test service.

### External latency

The tool can test latency against an external internet endpoint.

### Manufacturer identification

The project can download a public hardware-manufacturer database and cache it locally.

Features that do not require internet connectivity can still operate where platform data is available.

---

# 🔒 Local Web Interface

The interactive interface is designed to run locally.

The application can serve its dashboard through localhost, such as:

```text
http://127.0.0.1:8765
```

This keeps the primary interface local to the machine running WiFi X-Ray.

The tool does not require a remote cloud dashboard for the basic diagnostic workflow.

---

# 🕵️ Privacy Mode

WiFi X-Ray includes a privacy-oriented display mode intended for demonstrations and screenshots.

Privacy mode can hide sensitive network information from the visual interface.

This is useful when:

- Recording demonstrations
- Sharing screenshots
- Creating tutorials
- Publishing documentation
- Showing the dashboard publicly
- Presenting the tool to other users

The project can also support privacy behavior through the relevant interface controls or query parameters.

---

# 🛡️ Responsible Network Scanning

WiFi X-Ray is intended for:

- Your own home network
- Networks you administer
- Networks where you have explicit permission to perform diagnostics

Do not use the tool to inspect networks you are not authorized to analyze.

Examples of networks that should not be scanned without authorization include:

- Neighbour networks
- School networks
- College networks
- Company networks
- Hotel networks
- Café networks
- Public networks

The purpose of WiFi X-Ray is:

```text
Visibility
+
Diagnostics
+
Troubleshooting
+
Authorized administration
```

It is not designed for unauthorized access.

---

# 🧩 How WiFi X-Ray Works

The overall diagnostic workflow can be represented as:

```text
┌──────────────────────────┐
│        User Starts       │
│      Wi-Fi Diagnosis     │
└─────────────┬────────────┘
              │
              ▼
┌──────────────────────────┐
│     Local Collection     │
│                          │
│ • Wi-Fi information      │
│ • Nearby networks        │
│ • Local devices          │
│ • Gateway information    │
└─────────────┬────────────┘
              │
              ▼
┌──────────────────────────┐
│     Performance Tests    │
│                          │
│ • Latency                │
│ • Packet loss            │
│ • Download speed         │
│ • Upload speed           │
│ • Load latency           │
└─────────────┬────────────┘
              │
              ▼
┌──────────────────────────┐
│       Analysis Engine    │
│                          │
│ • Signal analysis        │
│ • Channel overlap        │
│ • Interference estimate  │
│ • Performance analysis   │
│ • Health scoring         │
└─────────────┬────────────┘
              │
              ▼
┌──────────────────────────┐
│    Findings & Advice     │
│                          │
│ • Problems               │
│ • Explanations           │
│ • Recommendations        │
└─────────────┬────────────┘
              │
              ▼
┌──────────────────────────┐
│      HTML Dashboard      │
│                          │
│ Interactive diagnostics   │
│ and network information   │
└──────────────────────────┘
```

---

# 🏗️ Architecture

WiFi X-Ray separates data collection, analysis, scoring, and presentation.

A simplified architecture looks like:

```text
                 Operating System
                        │
          ┌─────────────┼─────────────┐
          │             │             │
          ▼             ▼             ▼
      Wi-Fi Data    Network Data   Performance
          │             │             │
          └─────────────┼─────────────┘
                        │
                        ▼
                Collection Layer
                        │
                        ▼
                 Analysis Engine
                        │
        ┌───────────────┼────────────────┐
        │               │                │
        ▼               ▼                ▼
   Channel          Performance       Security
   Analysis          Analysis          Analysis
        │               │                │
        └───────────────┼────────────────┘
                        │
                        ▼
                  Health Scoring
                        │
                        ▼
               Findings & Advice
                        │
                        ▼
                  HTML Report
                        │
                        ▼
                   Browser
```

The separation makes the project easier to maintain and allows platform-specific collection logic to remain independent from analysis and presentation.

---

# 🖥️ Platform Support

WiFi X-Ray is designed to work with operating-system-specific network information.

The project can use platform-native tools where appropriate.

Examples include:

### Windows

```text
netsh
```

### Linux

```text
iw
nmcli
```

### macOS

```text
system_profiler
networkQuality
```

The exact information available depends on:

- Operating system
- OS version
- Wireless adapter
- Driver
- Permissions
- Network configuration

---

# 💻 Requirements

## Python

WiFi X-Ray requires:

```text
Python 3.9+
```

The project is intentionally designed to avoid a large dependency stack.

---

## Operating System

The project is designed with cross-platform architecture in mind.

Supported information collection depends on the platform implementation and available system commands.

Some features may behave differently between:

- Windows
- macOS
- Linux

---

# 📦 Installation

Clone the repository:

```bash
git clone https://github.com/mrDuice/WiFiXRay.git
```

Enter the project directory:

```bash
cd WiFiXRay
```

Run the application:

```bash
python -m wifixray
```

The local dashboard can then be opened through the local web interface.

---

# 🪟 Windows

Windows users can also use the included launcher:

```text
run_windows.bat
```

Double-clicking the batch file can start the application without manually entering the Python module command.

---

# ▶️ Basic Usage

Start WiFi X-Ray:

```bash
python -m wifixray
```

The application starts the local web interface.

The default behavior is intentionally controlled by the user.

A diagnostic run does not automatically start continuous network scanning.

---

# 🧪 Demo Mode

WiFi X-Ray can provide demo/sample data so the interface can be explored without performing a real network scan.

Example:

```bash
python -m wifixray --demo
```

Demo mode is useful for:

- Development
- Testing
- Presentations
- UI demonstrations
- Documentation
- Learning the interface

Demo data should not be interpreted as real network measurements.

---

# 📄 Generate a Report

A complete diagnostic report can be generated and saved as an HTML file.

Example:

```bash
python -m wifixray --report out.html
```

This allows the diagnostic result to be saved for later review.

Remember that real reports may contain network-specific information.

---

# 🌐 Custom Port

The local interface can be started on a custom port.

Example:

```bash
python -m wifixray --port 9000
```

The application can then be accessed through the selected localhost port.

---

# 🚫 Disable Browser Opening

If you do not want the application to automatically open the browser:

```bash
python -m wifixray --no-browser
```

This is useful for:

- Remote terminal sessions
- Development
- Automated testing
- Manual browser access

---

# 📴 Offline Mode

WiFi X-Ray can be configured to avoid downloading the external device-manufacturer list.

Example:

```bash
python -m wifixray --offline
```

This can be useful when:

- Internet access is unavailable
- Testing offline behavior
- Working on restricted networks
- Reducing external network requests

---

# 📈 Internet Plan Speed

If the expected internet plan speed is known, it can be provided to the diagnostic engine.

Example:

```bash
python -m wifixray --plan 300
```

This represents an expected:

```text
300 Mbps
```

internet plan.

The information can then be used as context when evaluating measured internet performance.

---

# 🔬 Full Diagnostic Workflow

A typical full diagnostic workflow can include:

```text
1. Detect active Wi-Fi connection
              ↓
2. Collect Wi-Fi information
              ↓
3. Scan nearby networks
              ↓
4. Analyze channels
              ↓
5. Estimate interference
              ↓
6. Discover local devices
              ↓
7. Measure router latency
              ↓
8. Measure internet latency
              ↓
9. Measure packet loss
              ↓
10. Measure download performance
              ↓
11. Measure upload performance
              ↓
12. Measure latency under load
              ↓
13. Calculate health score
              ↓
14. Generate findings
              ↓
15. Generate recommendations
              ↓
16. Display diagnostic dashboard
```

The actual workflow depends on platform capabilities and the options selected.

---

# 📊 What WiFi X-Ray Measures

| Category | Measurements |
|---|---|
| Wi-Fi | SSID, signal, band, channel, width, link speed, security |
| Nearby networks | SSID, BSSID, signal, band, channel, security |
| Channel analysis | Channel overlap and estimated interference |
| Devices | Local IPs, available MAC information, names where available |
| Latency | Router and internet latency |
| Packet loss | Network packet-loss behavior |
| Speed | Download and upload performance |
| Load performance | Latency while the connection is busy |
| Security | Wireless security context |
| Health | Overall 0–100 project score |

---

# 🧮 Health Score Model

The health score combines several areas of network performance.

Conceptually:

```text
                  Wi-Fi Health
                       │
       ┌───────────────┼────────────────┐
       │               │                │
       ▼               ▼                ▼
    Signal         Performance       Security
       │               │                │
       ├───────┐       ├───────┐        │
       ▼       ▼       ▼       ▼        ▼
    Channel  Inter-  Speed   Latency  Security
             ference         under
                             load
                       │
                       ▼
                 Packet Loss
                       │
                       ▼
                 Final Score
                  0 – 100
```

The score is intended to provide a quick overview rather than replace detailed measurements.

---

# 📶 Understanding Wi-Fi Channels

Wi-Fi networks operate on shared radio spectrum.

Multiple access points can operate near each other.

When channels overlap, wireless devices may experience increased contention.

WiFi X-Ray therefore considers:

```text
Channel
+
Signal strength
+
Channel overlap
```

when estimating the potential impact of neighbouring networks.

However:

```text
Strong signal ≠ high traffic
```

and:

```text
Weak signal ≠ zero impact
```

The tool cannot directly determine how much traffic another access point is generating simply from its signal strength.

---

# 📡 2.4 GHz and 5 GHz

WiFi X-Ray can distinguish wireless bands where the operating system exposes the necessary information.

The report can help compare:

```text
2.4 GHz
```

and:

```text
5 GHz
```

network environments.

Different bands have different propagation characteristics and channel layouts.

The tool reports observations rather than automatically changing the preferred band.

---

# 📱 Device Discovery Limitations

Network discovery is not guaranteed to identify every connected device.

A device may be missing because it:

- Is sleeping
- Is temporarily disconnected
- Ignores discovery traffic
- Uses firewall rules
- Does not respond to the discovery method
- Is located behind network segmentation
- Is otherwise invisible to the local discovery workflow

Therefore:

> **A device missing from a scan does not necessarily mean that the device is not connected.**

The router's own device list can sometimes provide additional information.

---

# 🏠 Router Device Workflow

When additional router information is required, the workflow can be:

```text
Open router interface
        ↓
Log in directly to the router
        ↓
Open connected-device page
        ↓
Copy relevant device information
        ↓
Process the information locally
        ↓
Combine it with scan results
        ↓
Generate an enriched report
```

The router password is not required by WiFi X-Ray itself.

The user should authenticate directly with the router.

---

# 📋 Scan-Only vs Router-Enriched Results

| Capability | Scan Only | Router Data |
|---|---:|---:|
| Wi-Fi information | ✅ | ✅ |
| Nearby networks | ✅ | ✅ |
| Channel analysis | ✅ | ✅ |
| Internet speed | ✅ | ✅ |
| Latency | ✅ | ✅ |
| Device discovery | ✅ | ✅ |
| Router-known devices | ❌ | ✅ |
| Historical router devices | ❌ | ✅ |
| Router-provided names | Limited | Better |
| Router model | Limited | When available |
| Public IP information | Limited | When available |

The exact capabilities depend on the operating system and router.

---

# 🧠 Technical Interpretation

WiFi X-Ray intentionally separates **measurement** from **interpretation**.

For example:

```text
Measurement:

Signal = -76 dBm
Channel = 6
Nearby overlapping networks = 4
```

The tool can then interpret this as a potentially crowded wireless environment.

However, it does not claim:

```text
"This network is definitely causing your problem."
```

Instead, the report should communicate:

```text
"This condition may contribute to the observed problem."
```

This distinction is important because network performance is affected by multiple variables.

---

# ⚠️ Known Limitations

WiFi X-Ray is intentionally transparent about its limitations.

## Windows Parsing

Windows wireless information is obtained through system command output.

Different Windows versions, drivers, and display languages may produce different output.

Some parsers may therefore require platform-specific adjustments.

---

## Windows Channel Width

Some Windows environments may not expose channel-width information directly.

Where required, the project may infer or mark the value as assumed.

---

## macOS Wireless Visibility

macOS can restrict what command-line tools expose about nearby wireless networks.

As a result, nearby network names may sometimes be unavailable.

The analysis may then rely on:

- Channel
- Signal
- Other available wireless information

---

## Device Discovery

Device discovery cannot guarantee complete visibility.

Sleeping devices and hosts that ignore probes may not appear.

---

## Interference Estimation

WiFi X-Ray estimates interference based on observed signal strength and channel overlap.

It does not directly measure the amount of traffic generated by every neighbouring access point.

---

## Speed Testing

Internet speed varies over time.

A speed test represents the connection's performance at the time of measurement.

It does not guarantee future performance.

Very fast connections may also require specialized speed-testing tools for highly accurate gigabit-level measurements.

---

## Health Score

The health score is specific to WiFi X-Ray.

It should not be interpreted as an official Wi-Fi certification.

---

# 🔧 Troubleshooting

## WiFi X-Ray does not start

Check Python:

```bash
python --version
```

Make sure Python 3.9 or newer is available.

Then try:

```bash
python -m wifixray
```

---

## No Wi-Fi information appears

Possible causes include:

- Wi-Fi adapter unavailable
- Wi-Fi disabled
- Unsupported platform command
- Insufficient system information
- Driver limitations
- Permission restrictions

Verify that the computer is actually connected to Wi-Fi.

---

## No nearby networks appear

Possible causes include:

- Platform restrictions
- Wireless adapter limitations
- Permission settings
- Driver behavior
- Operating-system limitations

On some platforms, nearby network information is more restricted than on others.

---

## No devices appear

Possible reasons:

- Devices are sleeping
- Devices do not respond to discovery
- Firewall restrictions
- Network isolation
- Unsupported network topology
- Device privacy features

A router device list may provide additional information.

---

## Speed test does not work

The speed test requires internet access.

Try the diagnostic without speed testing if supported:

```bash
python -m wifixray --no-speed
```

---

## Need a demonstration without scanning

Use demo mode:

```bash
python -m wifixray --demo
```

---

# 📁 Project Structure

The project is organized into separate components for collection, analysis, scoring, presentation, and testing.

A simplified structure is:

```text
WiFiXRay/
│
├── LICENSE
├── README.md
├── pyproject.toml
├── run_windows.bat
│
├── wifixray/
│   ├── __main__.py
│   ├── app.py
│   ├── core.py
│   ├── analysis.py
│   ├── health.py
│   ├── latency.py
│   ├── speed.py
│   ├── discovery.py
│   ├── vendors.py
│   │
│   ├── platforms/
│   │   ├── __init__.py
│   │   ├── windows.py
│   │   ├── macos.py
│   │   └── linux.py
│   │
│   ├── ui/
│   │   └── index.html
│   │
│   ├── report.py
│   └── demo.py
│
└── tests/
```

The exact structure may evolve as the project develops.

---

# 🧩 Core Components

## `app.py`

Responsible for the local application/web-server layer.

It handles the local interface and communication between the browser and diagnostic engine.

---

## `core.py`

Coordinates the diagnostic session.

It manages the execution of the diagnostic workflow and prevents unnecessary concurrent scan jobs.

---

## `analysis.py`

Responsible for analytical operations such as:

- Channel overlap
- Interference estimation
- Channel evaluation
- Network relationship analysis

---

## `health.py`

Responsible for:

- Health scoring
- Diagnostic cards
- Findings
- Recommendations

---

## `latency.py`

Handles latency and related network responsiveness measurements.

---

## `speed.py`

Handles internet performance testing.

---

## `discovery.py`

Handles local-network device discovery.

---

## `vendors.py`

Provides hardware/vendor identification functionality where the required data is available.

---

## `platforms/`

Contains operating-system-specific collectors.

This architecture allows platform-specific behavior to remain separated from the main analysis engine.

---

## `report.py`

Responsible for generating the diagnostic report.

---

## `demo.py`

Provides sample data for testing and demonstration.

---

# 🧪 Testing

The project contains a test suite under:

```text
tests/
```

Tests can be executed using:

```bash
python -m unittest discover -s tests
```

Testing is important because network behavior differs between:

- Operating systems
- Network adapters
- Drivers
- Routers
- Network topologies
- Security configurations

---

# 🎨 User Interface

The dashboard is designed to present complex network information in a more understandable form.

The interface can provide:

- Health score
- Wi-Fi information
- Nearby networks
- Channel analysis
- Device information
- Latency
- Speed
- Findings
- Recommendations
- Privacy controls

The project intentionally avoids requiring a heavy desktop application framework.

The interface is delivered through a local web page.

---

# ⚡ Performance Philosophy

WiFi X-Ray is designed to remain lightweight.

The project avoids unnecessary complexity such as:

- Heavy desktop frameworks
- Large dependency stacks
- Continuous background scanning
- Unnecessary network requests
- Persistent monitoring by default

The diagnostic workflow is primarily user-triggered.

Nothing significant is continuously measured unless the user starts a diagnostic operation.

This makes the application more predictable and reduces unnecessary system and network activity.

---

# 📴 No Continuous Scanning by Default

WiFi X-Ray does not continuously scan the network simply because the application is open.

The user starts a diagnostic operation when required.

This design helps:

- Reduce network traffic
- Reduce CPU usage
- Reduce unnecessary scanning
- Improve privacy
- Make results easier to interpret

---

# 🧪 Demo vs Real Diagnostics

## Demo Mode

Uses sample data.

```bash
python -m wifixray --demo
```

Useful for:

- Testing
- Presentations
- Development
- UI demonstrations

---

## Real Diagnostics

Uses the computer's actual network environment.

```bash
python -m wifixray
```

Actual results depend on:

- Wi-Fi adapter
- Operating system
- Router
- Network configuration
- Internet connection
- Permissions

---

# 📊 Example Diagnostic Result

A conceptual result might look like:

```text
WiFi X-Ray
────────────────────────────

Health Score
82 / 100
Good

Wi-Fi
SSID: ExampleNetwork
Band: 5 GHz
Channel: 36
Signal: -58 dBm

Nearby Networks
2.4 GHz: Medium
5 GHz: Low

Devices
7 detected

Latency
Router: 4 ms
Internet: 18 ms

Load Latency
Idle: 18 ms
Under Load: 74 ms

Speed
Download: 214 Mbps
Upload: 132 Mbps

Finding
Latency increases significantly under load.

Recommendation
Investigate queueing/bufferbloat and router
traffic-management capabilities.
```

The values above are only an example.

Actual measurements depend entirely on the network being tested.

---

# 🔍 Example Questions

WiFi X-Ray is designed around practical diagnostic questions.

Examples:

```text
Why is my Wi-Fi slow?
```

```text
Is my Wi-Fi signal weak?
```

```text
Are nearby networks interfering with my Wi-Fi?
```

```text
Which channel is my Wi-Fi using?
```

```text
How many devices are visible on my network?
```

```text
What is my current Wi-Fi speed?
```

```text
How much latency does my network have?
```

```text
Does my latency increase under load?
```

```text
How healthy is my Wi-Fi?
```

---

# 🧭 Diagnostic Philosophy

WiFi X-Ray follows a simple principle:

> **Do not just collect data. Make the data understandable.**

The workflow therefore attempts to connect:

```text
Raw Network Data
        ↓
Measurements
        ↓
Analysis
        ↓
Context
        ↓
Findings
        ↓
Recommendations
```

This makes the tool useful not only for technically experienced users, but also for users who want to understand why their Wi-Fi behaves differently from what they expect.

---

# 🧱 Design Principles

## 1. Lightweight

Keep the application practical for ordinary computers.

---

## 2. Read-only

Observe the network instead of automatically modifying it.

---

## 3. Local-first

Keep diagnostic processing local whenever practical.

---

## 4. Transparent

Explain what is measured and acknowledge limitations.

---

## 5. Cross-platform

Use platform-specific collectors where required.

---

## 6. Minimal dependencies

Avoid unnecessary packages and heavy frameworks.

---

## 7. User-controlled

The user decides when a diagnostic operation begins.

---

## 8. Practical output

Measurements should lead to understandable findings.

---

# 🔐 Security Considerations

WiFi X-Ray is a network diagnostics project.

It intentionally avoids offensive wireless functionality.

It does not provide workflows for:

- Password cracking
- Authentication bypass
- Deauthentication attacks
- Packet injection
- Router exploitation
- Credential theft
- Unauthorized access
- Malware deployment
- Persistence
- Network compromise

The project should be used only for systems and networks where the user has authorization.

---

# 🌐 Network Privacy

Network information can be sensitive even when it does not contain passwords.

For example:

```text
SSID
IP address
MAC address
Device hostname
Router information
Network topology
Public IP
```

may reveal information about a physical or organizational network.

Therefore:

> **Treat generated diagnostic reports as private data.**

Do not publish raw reports from a real network unless sensitive information has been removed.

---

# 📋 Before Sharing a Report

Before uploading or publishing diagnostic information, check for:

```text
[ ] SSID
[ ] BSSID
[ ] MAC addresses
[ ] Local IP addresses
[ ] Device names
[ ] Router information
[ ] Public IP address
[ ] Network topology
[ ] Diagnostic logs
```

Remove sensitive information before public sharing.

---

# 🗺️ Roadmap

Potential future improvements include:

- [ ] Improved Windows validation
- [ ] Expanded Linux support
- [ ] More router integrations
- [ ] Better device identification
- [ ] Improved Wi-Fi 6 visibility
- [ ] Improved Wi-Fi 6E visibility
- [ ] Improved Wi-Fi 7 visibility
- [ ] Better channel analysis
- [ ] Historical scan comparison
- [ ] More detailed signal analysis
- [ ] Additional network-health metrics
- [ ] Improved dashboard customization
- [ ] More platform-specific collectors
- [ ] Improved report export options
- [ ] Better long-term performance comparison
- [ ] Additional router compatibility

The roadmap may change as the project evolves.

---

# 🤝 Contributing

Contributions are welcome.

If you want to improve WiFi X-Ray:

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Test the diagnostic workflow.
5. Update documentation when necessary.
6. Open a pull request.

Example:

```bash
git checkout -b feature/improved-channel-analysis
```

Keep changes focused and avoid introducing unnecessary dependencies.

---

# 🧑‍💻 Development Guidelines

When contributing code, prefer:

```text
Simple implementation
        +
Clear naming
        +
Small modules
        +
Platform separation
        +
Minimal dependencies
        +
Tests
```

Avoid introducing complexity unless there is a clear technical reason.

Network diagnostic software can become difficult to maintain when platform-specific logic, UI code, and measurement logic are tightly coupled.

WiFi X-Ray therefore aims to keep these responsibilities separated.

---

# 🧪 Development Workflow

A typical development workflow is:

```text
Change Code
    ↓
Run Tests
    ↓
Run Demo
    ↓
Run Real Diagnostic
    ↓
Review Results
    ↓
Update Documentation
    ↓
Commit Changes
    ↓
Push to Repository
```

---

# 🐛 Reporting Issues

When reporting a problem, include useful technical context where possible.

For example:

```text
Operating System:
Python Version:
Wi-Fi Adapter:
WiFi X-Ray Version/Commit:
Error Message:
Command Used:
Expected Behavior:
Actual Behavior:
```

Avoid publishing sensitive information such as:

- Wi-Fi passwords
- Private keys
- Personal addresses
- Unredacted network reports
- Sensitive IP information

---

# 📚 Documentation

The project documentation should explain:

- Installation
- Usage
- Platform behavior
- Diagnostic measurements
- Scoring
- Limitations
- Privacy
- Security
- Development

As the project evolves, documentation should be updated alongside functional changes.

---

# ⚖️ Disclaimer

WiFi X-Ray is provided for:

- Legitimate network diagnostics
- Troubleshooting
- Education
- Authorized network administration
- Personal network analysis

You are responsible for ensuring that you have permission to scan and analyze the network you use the software on.

The developers are not responsible for misuse of the software.

---

# 📜 License

WiFi X-Ray is released under the **MIT License**.

See the:

```text
LICENSE
```

file for the complete license text.

---

# 🙏 Credits

WiFi X-Ray uses and/or references open-source and public resources where required by the implementation.

Relevant technologies may include:

- Python
- HTML
- CSS
- JavaScript
- Three.js
- Operating-system networking utilities
- Public hardware/vendor information

Individual licenses and attribution requirements should be respected according to the resources used by the project.

---

# ⭐ Support the Project

If WiFi X-Ray is useful to you:

- ⭐ Star the repository
- 🐛 Report bugs
- 💡 Suggest improvements
- 🔧 Submit pull requests
- 📖 Improve documentation
- 🧪 Help test platform compatibility

Community feedback helps improve the project.

---

# 🚀 Project Status

WiFi X-Ray is an evolving network diagnostics project.

The project focuses on making Wi-Fi troubleshooting easier by combining:

```text
Wi-Fi Information
        +
Nearby Network Analysis
        +
Channel Analysis
        +
Device Discovery
        +
Latency
        +
Packet Loss
        +
Internet Performance
        +
Health Scoring
        +
Plain-Language Recommendations
```

into a single lightweight workflow.

The project is intentionally designed to remain:

```text
Lightweight
Read-only
Local-first
Transparent
Practical
Cross-platform
```

---

# 🔭 Long-Term Vision

The long-term goal of WiFi X-Ray is to make network diagnostics easier to understand without hiding the technical details.

A user should be able to start with:

```text
"My Wi-Fi is slow."
```

and move through:

```text
Measure
   ↓
Understand
   ↓
Identify possible causes
   ↓
Validate
   ↓
Apply an appropriate fix
```

while still having access to the underlying technical information when required.

The project is not intended to replace enterprise network monitoring platforms.

Instead, it aims to provide a lightweight diagnostic layer between basic consumer Wi-Fi status screens and complex professional network-analysis tools.

---

# 🧠 What WiFi X-Ray Does Not Claim

WiFi X-Ray does not claim that every observed condition is the definitive cause of a network problem.

For example:

```text
High channel overlap
```

does not automatically prove:

```text
"This is the reason your internet is slow."
```

Likewise:

```text
Unknown device
```

does not automatically mean:

```text
"Someone is attacking your network."
```

The tool provides observations, measurements, estimates, and recommendations.

Users should interpret results in the context of their network environment.

---

# 📌 Quick Reference

## Start

```bash
python -m wifixray
```

## Demo

```bash
python -m wifixray --demo
```

## Generate Report

```bash
python -m wifixray --report out.html
```

## Offline

```bash
python -m wifixray --offline
```

## No Browser

```bash
python -m wifixray --no-browser
```

## Custom Port

```bash
python -m wifixray --port 9000
```

## Internet Plan

```bash
python -m wifixray --plan 300
```

## Run Tests

```bash
python -m unittest discover -s tests
```

---

# 📦 Repository

```text
WiFiXRay
```

The repository contains the WiFi X-Ray source code, tests, documentation, and supporting project files.

---

# ⭐ WiFi X-Ray

**See your Wi-Fi. Understand your network. Find what is slowing it down.**

```text
┌───────────────────────────────────────────────┐
│                                               │
│                 WiFi X-Ray                    │
│                                               │
│       Measure • Analyze • Understand          │
│                                               │
│          Read-Only Wi-Fi Diagnostics          │
│                                               │
└───────────────────────────────────────────────┘
```

Built to make Wi-Fi diagnostics **clearer, lighter, and easier to understand.**

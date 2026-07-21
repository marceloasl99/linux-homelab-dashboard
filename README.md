<div align="center">

# 🏠 HomeLab Dashboard

### A lightweight, responsive monitoring and service portal for Ubuntu, LXD and Docker

Monitor the host, inspect LXD instances, view Docker containers, organize local services, check weather forecasts and keep the whole HomeLab accessible from one interface.

[![Python](https://img.shields.io/badge/Python-3.12%2B-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=flat-square&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Ubuntu](https://img.shields.io/badge/Ubuntu-Linux-E95420?style=flat-square&logo=ubuntu&logoColor=white)](https://ubuntu.com/)
[![LXD](https://img.shields.io/badge/LXD-Containers-F58025?style=flat-square&logo=canonical&logoColor=white)](https://canonical.com/lxd)
[![Docker](https://img.shields.io/badge/Docker-Monitoring-2496ED?style=flat-square&logo=docker&logoColor=white)](https://www.docker.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green?style=flat-square)](LICENSE)

**Designed for a trusted LAN or VPN — no database, no heavy monitoring stack, no Node.js build process.**

</div>

---

## 📌 Overview

HomeLab Dashboard is a compact self-hosted dashboard designed for small Linux servers running a combination of:

- Ubuntu Linux;
- LXD system containers and virtual machines;
- Docker workloads managed directly or through Portainer;
- local web applications and infrastructure services;
- storage devices, network interfaces and system services.

The project uses two lightweight components:

1. **Host Collector** — runs as a `systemd` service and periodically writes host, LXD and Docker metrics to a local JSON file.
2. **Web Dashboard** — a small Flask application that reads the collected data and presents a responsive web interface.

This separation allows the dashboard to monitor the real host without giving the browser direct administrative access to LXD or Docker.

---





<img width="1920" height="1014" alt="photo_2026-07-12_18-23-13" src="https://github.com/user-attachments/assets/a138a0be-8471-4cda-9018-af047ed50b56" />
<img width="1920" height="1014" alt="photo_2026-07-12_18-12-38" src="https://github.com/user-attachments/assets/12e98fc5-354a-434a-a21b-b0e18c782df8" />
<img width="1920" height="1014" alt="photo_2026-07-12_18-12-38 (6)" src="https://github.com/user-attachments/assets/ac6b0d2a-03d2-4ed6-8ffa-1449e70fde72" />
<img width="1920" height="1014" alt="photo_2026-07-12_18-12-38 (5)" src="https://github.com/user-attachments/assets/d2685ecf-6ac6-4564-bd78-d5bef093a9da" />
<img width="1920" height="1014" alt="photo_2026-07-12_18-12-38 (4)" src="https://github.com/user-attachments/assets/128c3960-ef68-46e9-8757-62e9713127b5" />
<img width="1920" height="1014" alt="photo_2026-07-12_18-12-38 (3)" src="https://github.com/user-attachments/assets/9a720afb-6974-4e1e-a9f6-092a1c56cf01" />
<img width="1920" height="1014" alt="photo_2026-07-12_18-12-38 (2)" src="https://github.com/user-attachments/assets/65a7869a-16ff-4718-a624-dac9394fbb26" />

## ✨ Main Features

### 🖥️ Host Monitoring

- CPU utilization and load average;
- total, used and available memory;
- swap utilization;
- uptime and boot time;
- hostname, operating system, kernel and architecture;
- CPU model and virtualization type;
- temperatures exposed by Linux thermal and hardware-monitor interfaces;
- mounted storage usage;
- network interfaces, IPv4 addresses and traffic counters;
- active TCP connection count;
- IP forwarding state;
- top processes by CPU usage;
- process PID, user, CPU, memory, RSS, elapsed time and command line;
- `systemd` service summary and failed units.

### 📦 LXD Monitoring

- complete instance inventory;
- running, stopped and frozen states;
- container and virtual-machine types;
- descriptions and profiles;
- IPv4 and IPv6 addresses;
- memory and swap usage;
- root disk usage;
- process count;
- accumulated CPU time;
- network interfaces and traffic counters;
- autostart configuration;
- configured CPU, memory and process limits;
- snapshot inventory;
- LXD server, storage and driver information.

### 🐳 Docker and Portainer Monitoring

Docker can be queried directly on the host or from inside a configurable LXD instance.

The dashboard displays:

- container name and ID;
- image;
- running or stopped state;
- health status;
- published ports;
- Docker networks;
- creation information;
- aggregate running, stopped, healthy and unhealthy counts.

Default nested-Docker example:

```text
Ubuntu host
└── LXD instance: x07-Ubuntu-Portainer
    ├── Docker Engine
    ├── Portainer
    └── Application containers
```

### 🔗 Editable Service Catalog

- add services directly from the browser;
- edit and remove existing entries;
- define name, URL, description, group and ports;
- mark frequently used services as favorites;
- enable or disable availability checks;
- support internal services without a web URL;
- search by name, URL, description, group or port;
- filter by group and availability state;
- compact list layout suitable for large service collections.

The catalog is stored in:

```text
/opt/homelab-dashboard/services.json
```

### ☁️ Multi-city Weather

Current conditions and a seven-day forecast are available for:

- São Paulo — primary location;
- Mairiporã;
- Campina Grande;
- Indaiatuba;
- Paris;
- Madrid;
- Montreal;
- New York;
- Rio de Janeiro.

Weather information includes:

- current and apparent temperature;
- humidity;
- cloud cover;
- precipitation;
- wind and gust speed;
- atmospheric pressure;
- daily minimum and maximum temperature;
- daily precipitation probability.

### 💱 Market Information

The dashboard can show reference values in Brazilian reais for:

- USD;
- EUR;
- CAD;
- GBP;
- BTC.

External responses are cached to reduce requests and avoid unnecessary API traffic.

> Exchange-rate information is informational only and must not be interpreted as financial advice or an executable market quote.

### 👤 Visitor Information

- client IP address observed by the dashboard;
- local-network identification for private addresses;
- approximate public-IP location when available;
- persistent server-side pageview counter;
- browser-specific pageview counter;
- page load time;
- current date and time.

### 🎨 Responsive Interface and Themes

The interface supports desktop, tablet and mobile layouts.

Available themes:

1. Ocean;
2. Midnight;
3. Emerald;
4. Purple;
5. Graphite;
6. Solar;
7. Crimson;
8. Cyan;
9. Light;
10. Cream.

The selected theme is stored locally in the browser.

---

## 🧱 Architecture

```text
┌─────────────────────────────────────────────────────────────┐
│                        Web Browser                          │
│        Desktop / Tablet / Mobile — HTTP port 8090          │
└──────────────────────────────┬──────────────────────────────┘
                               │
                               ▼
┌─────────────────────────────────────────────────────────────┐
│                    Flask Web Dashboard                      │
│  HTML + CSS + JavaScript + API endpoints + service editor  │
└──────────────────────────────┬──────────────────────────────┘
                               │ reads
                               ▼
┌─────────────────────────────────────────────────────────────┐
│       /var/lib/homelab-dashboard/status.json               │
│       /var/lib/homelab-dashboard/pageviews.json            │
└──────────────────────────────▲──────────────────────────────┘
                               │ writes
                               │
┌──────────────────────────────┴──────────────────────────────┐
│                    Host Collector                          │
│  /proc • /sys • ps • systemctl • ss • LXD API • Docker    │
└──────────────────────────────┬──────────────────────────────┘
                               │ optional nested Docker query
                               ▼
┌─────────────────────────────────────────────────────────────┐
│             LXD instance containing Docker                 │
│        lxc exec <instance> -- docker ps -a                 │
└─────────────────────────────────────────────────────────────┘
```

---

## 📁 Project Structure

```text
homelab-dashboard/
├── app.py
├── host-collector.py
├── config.json
├── services.json
├── requirements.txt
├── README.md
├── LICENSE
├── SECURITY.md
├── .gitignore
├── templates/
│   └── index.html
├── static/
│   ├── app.js
│   └── style.css
├── systemd/
│   ├── homelab-dashboard.service.example
│   └── homelab-collector.service.example
└── scripts/
    └── security-scan.sh
```

### Runtime Files

The following files are generated at runtime and should not be committed:

```text
/var/lib/homelab-dashboard/status.json
/var/lib/homelab-dashboard/pageviews.json
```

---

## ✅ Requirements

- Ubuntu or another modern Linux distribution;
- Python 3.10 or newer;
- Python virtual environment support;
- LXD, when LXD monitoring is required;
- Docker, either on the host or inside an LXD instance;
- `systemd` for automatic startup;
- network access to external data providers for weather, exchange rates, Bitcoin price and public-IP geolocation.

Recommended packages:

```bash
sudo apt update
sudo apt install -y python3 python3-venv python3-pip curl
```

---

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/marceloasl99/YOUR-REPOSITORY.git
cd YOUR-REPOSITORY
```

### 2. Create the Application Directory

```bash
sudo mkdir -p /opt/homelab-dashboard
sudo mkdir -p /var/lib/homelab-dashboard
```

### 3. Copy the Project

```bash
sudo cp -r \
  app.py \
  host-collector.py \
  config.json \
  services.json \
  requirements.txt \
  templates \
  static \
  /opt/homelab-dashboard/
```

### 4. Create the Python Environment

```bash
sudo python3 -m venv /opt/homelab-dashboard/venv
sudo /opt/homelab-dashboard/venv/bin/pip install --upgrade pip
sudo /opt/homelab-dashboard/venv/bin/pip install -r /opt/homelab-dashboard/requirements.txt
```

### 5. Set Collector Permissions

```bash
sudo chmod 755 /opt/homelab-dashboard/host-collector.py
```

### 6. Install the Systemd Services

Copy and adjust the example services:

```bash
sudo cp systemd/homelab-collector.service.example \
  /etc/systemd/system/homelab-collector.service

sudo cp systemd/homelab-dashboard.service.example \
  /etc/systemd/system/homelab-dashboard.service
```

Reload `systemd`:

```bash
sudo systemctl daemon-reload
```

Enable and start both services:

```bash
sudo systemctl enable --now homelab-collector
sudo systemctl enable --now homelab-dashboard
```

### 7. Open the Dashboard

```text
http://SERVER_IP:8090
```

Example:

```text
http://192.168.15.87:8090
```

---

## ⚙️ Configuration

### Dashboard Configuration

File:

```text
/opt/homelab-dashboard/config.json
```

Example:

```json
{
  "site_name": "HomeLab HP T430",
  "latitude": -23.5505,
  "longitude": -46.6333,
  "refresh_seconds": 10,
  "collector_file": "/var/lib/homelab-dashboard/status.json",
  "services_file": "services.json"
}
```

After changing `config.json`, restart the web dashboard:

```bash
sudo systemctl restart homelab-dashboard
```

### Docker Inside an LXD Instance

Edit:

```text
/etc/systemd/system/homelab-collector.service
```

Set:

```ini
Environment="LXC_BIN=/usr/sbin/lxc"
Environment="DOCKER_LXD_INSTANCE=x07-Ubuntu-Portainer"
```

Apply the change:

```bash
sudo systemctl daemon-reload
sudo systemctl restart homelab-collector
```

Test the nested Docker command manually:

```bash
/usr/sbin/lxc exec x07-Ubuntu-Portainer -- docker ps -a
```

To query Docker directly on the host, use an empty value:

```ini
Environment="DOCKER_LXD_INSTANCE="
```

### Adding Services

Services can be created from the **Services** page or edited manually in:

```text
/opt/homelab-dashboard/services.json
```

Example entry:

```json
{
  "id": "nodered",
  "name": "Node-RED",
  "group": "iot",
  "url": "http://192.168.15.87:1880/",
  "description": "Flow-based automation",
  "ports": "1880/TCP",
  "favorite": true,
  "enabled": true,
  "verify_tls": true
}
```

Internal service without a web interface:

```json
{
  "id": "opc-router",
  "name": "OPC Router",
  "group": "iot",
  "url": "",
  "description": "Internal OPC integration runtime",
  "favorite": false,
  "enabled": true,
  "check": false
}
```

---

## 🔧 Service Management

### Check Status

```bash
systemctl status homelab-collector --no-pager -l
systemctl status homelab-dashboard --no-pager -l
```

### Restart

```bash
sudo systemctl restart homelab-collector
sudo systemctl restart homelab-dashboard
```

### View Collector Logs

```bash
journalctl -u homelab-collector -n 100 --no-pager
```

Follow the logs:

```bash
journalctl -u homelab-collector -f
```

### View Dashboard Logs

```bash
journalctl -u homelab-dashboard -n 100 --no-pager
```

### Test the Health Endpoint

```bash
curl http://127.0.0.1:8090/health
```

Expected response:

```json
{
  "ok": true
}
```

### Check the Listening Port

```bash
ss -lntp | grep ':8090'
```

### Inspect Collected Data

```bash
python3 -m json.tool \
  /var/lib/homelab-dashboard/status.json \
  | less
```

---

## 🌐 API Endpoints

| Endpoint | Description |
|---|---|
| `/` | Dashboard interface |
| `/health` | Application health check |
| `/api/status` | Host, LXD, Docker, storage, network and process information |
| `/api/services` | Service catalog with availability state |
| `/api/services/config` | Read or update the service catalog |
| `/api/weather/all` | Weather and forecast for all configured cities |
| `/api/market` | Fiat and Bitcoin reference values in BRL |
| `/api/visitor` | Visitor IP, location and pageview information |

Example:

```bash
curl -s http://127.0.0.1:8090/api/status \
  | python3 -m json.tool
```

---

## 📱 Mobile Usage

On screens smaller than the desktop breakpoint:

- the sidebar becomes an off-canvas navigation menu;
- the menu opens through the `☰` button;
- cards reorganize into fewer columns;
- service rows become stacked;
- large process tables use horizontal scrolling;
- weather forecasts use horizontal scrolling;
- touch targets and spacing are adjusted for mobile use.

If a mobile browser retains an old interface, clear the site cache or reload with a version query:

```text
http://SERVER_IP:8090/?v=5
```

---

## 🔒 Security and Privacy

This project is designed for a trusted private network.

### Recommended

- keep the dashboard accessible only through LAN or VPN;
- add authentication before using a reverse proxy;
- keep LXD, Portainer and other administrative interfaces off the public Internet;
- protect the `services.json` write endpoint;
- review files with the included security scanner before publishing changes.

Run:

```bash
chmod +x scripts/security-scan.sh
./scripts/security-scan.sh .
```

### Never Commit

- passwords;
- API keys;
- access tokens;
- private certificates and private keys;
- SSH keys;
- cookies or authenticated sessions;
- personal names and email addresses;
- cloud-init files containing credentials;
- `plain_text_passwd`;
- `.env` files;
- backups containing previous secrets;
- runtime status and pageview files.

The repository may intentionally contain private IP addresses, internal ports, hostnames, LXD instance names and Docker container names when these are considered acceptable for the HomeLab owner.

---

## 🧹 Runtime and Pageviews

The server-side pageview counter is stored at:

```text
/var/lib/homelab-dashboard/pageviews.json
```

Reset the counter:

```bash
sudo rm -f /var/lib/homelab-dashboard/pageviews.json
```

The browser also stores a local pageview value using `localStorage`.

---

## 🛠️ Troubleshooting

### Dashboard Does Not Open

```bash
systemctl status homelab-dashboard --no-pager -l
ss -lntp | grep ':8090'
curl -v http://127.0.0.1:8090/health
```

### LXD Instances Are Missing

Confirm the executable:

```bash
command -v lxc
```

Test the API:

```bash
/usr/sbin/lxc query '/1.0/instances?recursion=2' \
  | python3 -m json.tool \
  | head -100
```

Check the collector environment:

```bash
systemctl show homelab-collector \
  --property=Environment \
  --no-pager
```

### Docker Containers Are Missing

Test Docker inside the configured LXD instance:

```bash
/usr/sbin/lxc exec x07-Ubuntu-Portainer -- docker ps -a
```

Verify:

```ini
Environment="DOCKER_LXD_INSTANCE=x07-Ubuntu-Portainer"
```

Then restart:

```bash
sudo systemctl daemon-reload
sudo systemctl restart homelab-collector
```

### System Page Has No Process Data

Confirm the collector contains the system collector:

```bash
grep -n 'def system_details' \
  /opt/homelab-dashboard/host-collector.py
```

Restart and wait for a new cycle:

```bash
sudo systemctl restart homelab-collector
sleep 20
```

### Browser Shows an Old Version

Use a forced reload:

```text
Ctrl + F5
```

Or open:

```text
http://SERVER_IP:8090/?v=5
```

---

## ⚡ Performance

The dashboard is intended for low-resource HomeLab servers.

The architecture avoids:

- databases;
- Prometheus;
- Grafana;
- Node.js build pipelines;
- continuous high-frequency polling;
- heavy frontend frameworks.

Metrics are stored in a small JSON file and short chart histories remain in browser memory.

Suggested refresh interval:

```json
{
  "refresh_seconds": 10
}
```

---

## 🗺️ Roadmap

Possible future improvements:

- persistent performance history;
- optional SQLite storage;
- authentication and role-based access;
- start, stop and restart actions with explicit authorization;
- WebSocket updates;
- configurable alert thresholds;
- notification integrations;
- service icons uploaded through the interface;
- import and export of service catalogs;
- drag-and-drop service ordering;
- Prometheus-compatible metrics endpoint;
- configurable cities through the browser;
- optional offline Chart.js asset.

---

## 🤝 Contributing

Contributions are welcome.

1. Fork the repository.
2. Create a branch:

```bash
git checkout -b feature/my-improvement
```

3. Make the changes.
4. Run the security scan:

```bash
./scripts/security-scan.sh .
```

5. Commit:

```bash
git commit -m "Add my improvement"
```

6. Push the branch and open a pull request.

Please do not include real passwords, tokens, private keys or personal information in issues, screenshots, logs or pull requests.

---

## 📄 License

This project is distributed under the [MIT License](LICENSE).

---

## 🙏 External Services

The dashboard can retrieve information from:

- Open-Meteo — weather and forecasts;
- Frankfurter — fiat exchange-rate reference data;
- CoinGecko — Bitcoin price reference data;
- IPWhois — approximate public-IP geolocation.

Availability, response format and usage limits are controlled by the respective providers.

---

<div align="center">

**HomeLab Dashboard — one lightweight interface for the whole lab.**

</div>

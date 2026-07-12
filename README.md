# HomeLab Dashboard

Responsive dashboard for an Ubuntu HomeLab with LXD, Docker/Portainer, host metrics, processes, storage, network, editable service catalog, multi-city weather, exchange rates, visitor information, pageviews, and multiple themes.

## Repository contents
- `app.py`: Flask backend and APIs
- `host-collector.py`: host, LXD, Docker and system collector
- `config.json`: dashboard configuration
- `services.json`: actual HomeLab service catalog
- `templates/index.html`: dashboard interface
- `static/`: JavaScript and CSS
- `systemd/`: service examples

## Install
```bash
sudo apt update
sudo apt install -y python3-venv
sudo mkdir -p /opt/homelab-dashboard /var/lib/homelab-dashboard
sudo cp -r app.py host-collector.py config.json services.json templates static requirements.txt /opt/homelab-dashboard/
python3 -m venv /opt/homelab-dashboard/venv
/opt/homelab-dashboard/venv/bin/pip install -r /opt/homelab-dashboard/requirements.txt
sudo cp systemd/*.example /etc/systemd/system/
```

Adjust the systemd filenames and environment values to your server before enabling them.

## Security
This repository intentionally keeps real private IPs, ports, instance names and container names. Do not commit passwords, API keys, tokens, personal names, private certificates, SSH keys, cookies, cloud-init credentials, `plain_text_passwd`, runtime status, pageviews or backup files.

## License
MIT

# ansible-ai
Ansible roles and playbooks that were created using AI

## Roles

| Role | Playbook | Description |
|---|---|---|
| [`claude_remote_control`](roles/claude_remote_control/README.md) | [`playbooks/claude-remote-control.yml`](playbooks/claude-remote-control.yml) | Runs Claude Code Remote Control as a systemd user service with automatic session resume |
| [`codex_remote_control`](roles/codex_remote_control/README.md) | [`playbooks/codex-remote-control.yml`](playbooks/codex-remote-control.yml) | Installs Codex CLI and runs Remote Control as a systemd user service |
| [`opencode_remote_control`](roles/opencode_remote_control/README.md) | [`playbooks/opencode-remote-control.yml`](playbooks/opencode-remote-control.yml) | Installs OpenCode v2 and runs its API and web server as a systemd user service |
| [`lva_aiy_voicehat`](roles/lva_aiy_voicehat/README.md) | [`playbooks/lva-aiy-voicehat.yml`](playbooks/lva-aiy-voicehat.yml) | Makes the Google AIY Voice HAT button and LED usable with Linux Voice Assistant |
| [`raspotify_homeassistant_hook`](roles/raspotify_homeassistant_hook/README.md) | [`playbooks/raspotify-homeassistant-hook.yml`](playbooks/raspotify-homeassistant-hook.yml) | Sends raspotify/librespot player events incl. track metadata to a Home Assistant webhook |
| [`sudo_rules`](roles/sudo_rules/README.md) | [`playbooks/sudo-rules.yml`](playbooks/sudo-rules.yml) | Grants sudo rights per user or group, with or without password, limited to specific commands or files |

## Usage

Run playbooks from the repository root so `ansible.cfg` (which sets
`roles_path = ./roles`) is picked up:

```bash
ansible-playbook -i inventory.ini playbooks/<playbook>.yml
```

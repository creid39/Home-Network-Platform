import argparse
import yaml
from pathlib import Path
from proxmoxer import ProxmoxAPI

PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

def extract_credentials(application: str):
    conf_file = PROJECT_ROOT / "conf" / "settings.yaml"
    print("Reading configuration file...")
    with conf_file.open("r", encoding="utf-8") as stream:
        config = yaml.safe_load(stream)

    if application not in config:
        raise KeyError(f"Missing '{application}' configuration in {conf_file}")

    return config[application]

def proxmox_login(proxmox_host: str, proxmox_username: str, proxmox_password: str):
    print("Logging into Proxmox...")
    proxmox_login = ProxmoxAPI(
        proxmox_host, user=proxmox_username, password=proxmox_password, verify_ssl=False 
    )
    return proxmox_login

def fetch_proxmox_nodes(login):
    for node in login.nodes.get():
        for vm in login.nodes(node["node"]).qemu.get():
            print(f"{vm['vmid']}. {vm['name']} => {vm['status']}")


def main():
    parser = argparse.ArgumentParser(prog="Home Network Platform", description="Enables visual representation of home network devices and connections")

    parser.add_argument('--login', type=str, required=True, choices=["proxmox", "tplink", "nas"])

    args = parser.parse_args()
    login = args.login

    if login == "proxmox":
        application = "proxmox"
        proxmox_credentials = extract_credentials(application)
        login = proxmox_login(proxmox_credentials["host"], proxmox_credentials["username"], proxmox_credentials["password"])
        fetch_proxmox_nodes(login)
    else:
        return

if __name__ == "__main__":
    main()
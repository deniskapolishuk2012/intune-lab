import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

import requests
from core.auth import get_access_token


def get_device_id(token: str, device_name: str) -> str | None:
    """
    Resolves a device name to its Azure AD (Entra ID) directory object ID.
    Requires Device.Read.All application permission.
    """
    url     = f"https://graph.microsoft.com/v1.0/devices?$filter=displayName eq '{device_name}'"
    headers = {"Authorization": f"Bearer {token}"}
    response = requests.get(url, headers=headers)
    if response.status_code == 200:
        devices = response.json().get("value", [])
        if devices:
            return devices[0].get("id")
        print(f"  ⚠️  Device '{device_name}' not found in Azure AD.")
        return None
    print(f"  ⚠️  Failed to search for '{device_name}' (HTTP {response.status_code}): {response.text}")
    return None


def add_devices_to_group():
    """
    Adds existing devices (by display name) as members of an existing
    Azure AD security group, without recreating the group.
    """
    print("\n=== Microsoft Graph: Add Devices to Existing Group ===\n")

    group_id = input("Group ID: ").strip()

    print("\nEnter device names one by one, empty line to finish.")
    device_names = []
    while True:
        name = input(f"  Device #{len(device_names)+1} (or Enter to finish): ").strip()
        if not name:
            break
        device_names.append(name)

    if not device_names:
        print("No devices entered, nothing to do.")
        return

    token = get_access_token()
    if not token:
        print("❌ Error: Could not obtain an access token.")
        return

    headers = {
        "Authorization": f"Bearer {token}",
        "Content-Type":  "application/json"
    }

    print("\nResolving and adding devices...")
    for name in device_names:
        device_id = get_device_id(token, name)
        if not device_id:
            continue

        url = f"https://graph.microsoft.com/v1.0/groups/{group_id}/members/$ref"
        payload = {
            "@odata.id": f"https://graph.microsoft.com/v1.0/directoryObjects/{device_id}"
        }
        response = requests.post(url, json=payload, headers=headers)

        if response.status_code == 204:
            print(f"  ✅ Added: {name}")
        elif response.status_code == 400 and "already exist" in response.text.lower():
            print(f"  ℹ️  Already a member: {name}")
        else:
            print(f"  ❌ Failed to add '{name}' (HTTP {response.status_code}): {response.text}")

    print("\nDone.")

if __name__ == "__main__":
    try:
        add_devices_to_group()
    except Exception as e:
        print(f"Critical error: {e}")

import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', '..'))

import requests
from core.auth import get_access_token

# Attack Surface Reduction rules — each is its own child choice setting under
# the "device_vendor_msft_policy_config_defender_attacksurfacereductionrules"
# SettingGroupCollection. Choice values are suffixed _off/_block/_audit/_warn.
ASR_RULES = {
    "Block credential stealing from LSASS":
        "device_vendor_msft_policy_config_defender_attacksurfacereductionrules_blockcredentialstealingfromwindowslocalsecurityauthoritysubsystem",
    "Block Office apps from creating child processes":
        "device_vendor_msft_policy_config_defender_attacksurfacereductionrules_blockallofficeapplicationsfromcreatingchildprocesses",
}


def create_asr_rules():
    """
    Creates an Attack Surface Reduction (ASR) rules profile via Settings Catalog API.

    Rules configured (Block mode):
    - Block credential stealing from LSASS (T1003 mitigation)
    - Block Office apps from creating child processes
    """
    print("\n=== Create Profile: Attack Surface Reduction Rules ===")
    print("Rules: LSASS credential theft block, Office child process block\n")

    name = input("Profile name [Windows - ASR Rules]: ").strip() or "Windows - ASR Rules"
    desc = input("Description [LSASS protection + Office child process block]: ").strip() or "LSASS protection + Office child process block"

    token = get_access_token()
    if not token:
        print("❌ Error: Could not obtain an access token.")
        return

    children = [
        {
            "@odata.type": "#microsoft.graph.deviceManagementConfigurationChoiceSettingInstance",
            "settingDefinitionId": setting_id,
            "choiceSettingValue": {
                "@odata.type": "#microsoft.graph.deviceManagementConfigurationChoiceSettingValue",
                "value": f"{setting_id}_block"
            }
        }
        for setting_id in ASR_RULES.values()
    ]

    payload = {
        "name":         name,
        "description":  desc,
        "platforms":    "windows10",
        "technologies": "mdm,microsoftSense",
        "settings": [
            {
                "settingInstance": {
                    "@odata.type": "#microsoft.graph.deviceManagementConfigurationGroupSettingCollectionInstance",
                    "settingDefinitionId": "device_vendor_msft_policy_config_defender_attacksurfacereductionrules",
                    "groupSettingCollectionValue": [
                        {
                            "children": children
                        }
                    ]
                }
            }
        ]
    }

    url     = "https://graph.microsoft.com/beta/deviceManagement/configurationPolicies"
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}

    print(f"\nCreating '{name}'...")
    for rule_name in ASR_RULES:
        print(f"  - {rule_name} -> Block")

    response = requests.post(url, json=payload, headers=headers)

    if response.status_code == 201:
        data = response.json()
        print(f"\n✅ Success! ASR Rules profile created.")
        print(f"Name: {data.get('name')}")
        print(f"ID:   {data.get('id')}")
    else:
        print(f"\n❌ Failed (HTTP {response.status_code}):")
        print(response.text)

if __name__ == "__main__":
    try:
        create_asr_rules()
    except Exception as e:
        print(f"Critical error: {e}")

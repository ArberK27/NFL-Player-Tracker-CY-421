from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient

KEY_VAULT_URL = "https://nflplayertrackerkv-arber.vault.azure.net/"
SECRET_NAME = "NFLPlayerTrackerApiKey"

credential = DefaultAzureCredential(
    exclude_environment_credential=True,
    exclude_workload_identity_credential=True,
    exclude_shared_token_cache_credential=True,
    exclude_visual_studio_code_credential=True,
    exclude_powershell_credential=True,
    exclude_developer_cli_credential=True,
    exclude_broker_credential=True,
    process_timeout=60
)

client = SecretClient(
    vault_url=KEY_VAULT_URL,
    credential=credential
)

secret = client.get_secret(SECRET_NAME)

print("Key Vault connection worked")
print("Secret was retrieved successfully")
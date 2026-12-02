import azure.functions as func
import json
import os
import functools
import logging
from datetime import datetime, timezone

from microsoft.opentelemetry import use_microsoft_opentelemetry
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from repository import Repository


# --------------------------------------------------
# Application setup
# --------------------------------------------------

app = func.FunctionApp(http_auth_level=func.AuthLevel.ANONYMOUS)


# --------------------------------------------------
# Application Insights / OpenTelemetry setup
# --------------------------------------------------

telemetry_logger = logging.getLogger("nfl-player-tracker")
telemetry_logger.setLevel(logging.INFO)

use_microsoft_opentelemetry(
    enable_azure_monitor=True,
    logger_name="nfl-player-tracker"
)


# --------------------------------------------------
# Custom authentication error
# --------------------------------------------------

class AuthError(Exception):
    pass


# --------------------------------------------------
# Wrapper to handle authentication and unexpected errors
# --------------------------------------------------

def handle_exceptions(handler):

    @functools.wraps(handler)
    def wrapper(*args, **kwargs):

        try:
            return handler(*args, **kwargs)

        except AuthError as exc:
            return func.HttpResponse(
                json.dumps({"error": str(exc)}),
                status_code=401,
                mimetype="application/json"
            )

        except Exception:
            logging.exception("UNHANDLED ERROR")

            return func.HttpResponse(
                json.dumps({"error": "Internal Server Error"}),
                status_code=500,
                mimetype="application/json"
            )

    return wrapper


# --------------------------------------------------
# Azure Key Vault setup
# --------------------------------------------------

KEY_VAULT_URL = os.environ.get("KEY_VAULT_URL")
SECRET_NAME = "NFLPlayerTrackerApiKey"


# DefaultAzureCredential will:
# - Use Azure CLI when running locally
# - Use Managed Identity when deployed to Azure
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


secret_client = SecretClient(
    vault_url=KEY_VAULT_URL,
    credential=credential
)


# --------------------------------------------------
# Check API key
# --------------------------------------------------

def validate_api_key(req):

    # Get the correct API key from Azure Key Vault
    secret = secret_client.get_secret(SECRET_NAME)
    correct_key = secret.value

    # Get the API key sent by the user
    given_key = req.headers.get("x-api-key")

    # Reject missing or incorrect API keys
    if not given_key or given_key != correct_key:
        raise AuthError("Unauthorized")


# --------------------------------------------------
# Repository
# --------------------------------------------------

repository = Repository()


# --------------------------------------------------
# GET all NFL players
# --------------------------------------------------

@app.route(route="players", methods=["GET"])
@handle_exceptions
def get_players(req: func.HttpRequest) -> func.HttpResponse:

    validate_api_key(req)

    players = repository.get_all()

    return func.HttpResponse(
        json.dumps(players),
        status_code=200,
        mimetype="application/json"
    )


# --------------------------------------------------
# POST - Create a new NFL player
# --------------------------------------------------

@app.route(route="players", methods=["POST"])
@handle_exceptions
def create_player(req: func.HttpRequest) -> func.HttpResponse:

    validate_api_key(req)

    try:
        data = req.get_json()

    except ValueError:
        return func.HttpResponse(
            json.dumps({"error": "Invalid JSON"}),
            status_code=400,
            mimetype="application/json"
        )

    # Check required fields
    if (
        "name" not in data
        or "team" not in data
        or "position" not in data
        or "number" not in data
    ):
        return func.HttpResponse(
            json.dumps({
                "error": "Missing required player information"
            }),
            status_code=400,
            mimetype="application/json"
        )

    new_player = repository.create(data)

    return func.HttpResponse(
        json.dumps(new_player),
        status_code=201,
        mimetype="application/json"
    )


# --------------------------------------------------
# PUT - Update an existing NFL player
# --------------------------------------------------

@app.route(route="players/{player_id}", methods=["PUT"])
@handle_exceptions
def update_player(req: func.HttpRequest) -> func.HttpResponse:

    validate_api_key(req)

    try:
        player_id = int(req.route_params.get("player_id"))
        data = req.get_json()

    except (ValueError, TypeError):
        return func.HttpResponse(
            json.dumps({"error": "Invalid request"}),
            status_code=400,
            mimetype="application/json"
        )

    player = repository.update(player_id, data)

    if player is None:
        return func.HttpResponse(
            json.dumps({"error": "Player not found"}),
            status_code=404,
            mimetype="application/json"
        )

    return func.HttpResponse(
        json.dumps(player),
        status_code=200,
        mimetype="application/json"
    )


# --------------------------------------------------
# DELETE - Delete an NFL player
# --------------------------------------------------

@app.route(route="players/{player_id}", methods=["DELETE"])
@handle_exceptions
def delete_player(req: func.HttpRequest) -> func.HttpResponse:

    validate_api_key(req)

    try:
        player_id = int(req.route_params.get("player_id"))

    except (ValueError, TypeError):
        return func.HttpResponse(
            json.dumps({"error": "Invalid player ID"}),
            status_code=400,
            mimetype="application/json"
        )

    deleted = repository.delete(player_id)

    if not deleted:
        return func.HttpResponse(
            json.dumps({"error": "Player not found"}),
            status_code=404,
            mimetype="application/json"
        )

    return func.HttpResponse(
        json.dumps({"message": "Player deleted"}),
        status_code=200,
        mimetype="application/json"
    )


# --------------------------------------------------
# PATCH - Validate all NFL players
# --------------------------------------------------

@app.route(route="players/validate", methods=["PATCH"])
@handle_exceptions
def validate_players(req: func.HttpRequest) -> func.HttpResponse:

    validate_api_key(req)

    updated_count = repository.validate_players()

    timestamp = datetime.now(timezone.utc).isoformat()

    # Custom Application Insights event
    telemetry_logger.info(
        "NFL player validation completed",
        extra={
            "microsoft.custom_event.name": "ValidationTriggered",
            "updatedCount": updated_count
        }
    )

    return func.HttpResponse(
        json.dumps({
            "updatedCount": updated_count,
            "timestamp": timestamp
        }),
        status_code=200,
        mimetype="application/json"
    )
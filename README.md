# NFL Player Tracker

## Project Overview

The NFL Player Tracker is a cloud-based REST API built for the CY 421 Cloud Computing final project.

The application allows users to create, read, update, and delete NFL player records. Player data is stored permanently in Azure SQL Database.

The project also includes API key authentication using Azure Key Vault, automated player validation using an Azure Logic App, monitoring with Application Insights, and a custom Azure Dashboard.

A frontend website and Bruno API collection are also included for testing and demonstration.

---

## Azure Services Used

- Azure Functions
- Azure SQL Database
- Azure Key Vault
- Azure Logic Apps
- Application Insights
- Azure Dashboard
- Microsoft Entra ID
- Managed Identity

---

## Architecture

The main application flow is:

Browser / Bruno  
→ Azure Function REST API  
→ Azure SQL Database

Security and monitoring services include:

- Azure Key Vault stores the API key.
- Azure Functions retrieves the API key using `DefaultAzureCredential`.
- The Function App connects to Azure SQL using managed identity.
- The Logic App retrieves the API key from Key Vault using managed identity.
- The Logic App automatically calls the validation endpoint.
- Application Insights records requests, failures, custom events, and dependencies.
- The Azure Dashboard displays application health and monitoring information.

---

## API Authentication

Every API endpoint requires an API key using the following HTTP header:

`x-api-key`

The API key is stored securely in Azure Key Vault.

The real API key is not stored in this repository.

---

## Deployed API

Base URL:

`https://nfl-player-tracker-arber-f5e4ctayfta2fdc5.westus-01.azurewebsites.net`

---

## API Reference

### GET All Players

Method and route:

`GET /api/players`

Purpose:

Retrieves all NFL players stored in Azure SQL.

Example successful response:

[
  {
    "id": 1,
    "name": "Patrick Mahomes",
    "team": "Kansas City Chiefs",
    "position": "QB",
    "number": 15,
    "active": true
  }
]

Expected status:

`200 OK`

---

### POST Create Player

Method and route:

`POST /api/players`

Required JSON input:

{
  "name": "Justin Jefferson",
  "team": "Minnesota Vikings",
  "position": "WR",
  "number": 18,
  "active": true
}

Successful requests create a new player in Azure SQL and return the generated player ID.

Expected status:

`201 Created`

Possible error:

`400 Bad Request`

This error occurs when required player information is missing.

---

### PUT Update Player

Method and route:

`PUT /api/players/{player_id}`

Example JSON input:

{
  "team": "Buffalo Bills",
  "number": 14
}

The API updates the selected player and saves the changes in Azure SQL.

Expected status:

`200 OK`

Possible error:

`404 Not Found`

This error occurs if the selected player does not exist.

---

### DELETE Player

Method and route:

`DELETE /api/players/{player_id}`

The API deletes the selected player from Azure SQL.

Example response:

{
  "message": "Player deleted"
}

Expected status:

`200 OK`

Possible error:

`404 Not Found`

This error occurs if the player does not exist.

---

### PATCH Validate Players

Method and route:

`PATCH /api/players/validate`

This endpoint evaluates all stored players with one request.

Validation rule:

If a player's jersey number is below `0` or above `99`, the player's `active` value is changed to `false`.

Players with valid jersey numbers keep their existing state.

Example response:

{
  "updatedCount": 1,
  "timestamp": "2026-11-27T19:00:00+00:00"
}

`updatedCount` represents the number of player records changed during the validation run.

The timestamp identifies when validation ran and includes the time zone.

Expected status:

`200 OK`

---

## Authentication Errors

If the API key is missing or incorrect, the API returns:

`401 Unauthorized`

Example response:

{
  "error": "Unauthorized"
}

---

## Persistent Storage

Player records are stored in Azure SQL Database.

Persistence was tested by:

1. Creating player records through the deployed API.
2. Recording the stored player information.
3. Restarting the Azure Function App.
4. Retrieving the same player records after restart.

The records remained available after the application restart.

This confirms that the API uses persistent Azure storage instead of temporary in-memory data.

---

## Managed Identity

The Azure Function App uses managed identity to connect to Azure SQL.

The Azure SQL database identity is configured as an external user.

The Function App identity has the following database roles:

- `db_datareader`
- `db_datawriter`

This allows the Function App to read and modify the player records while avoiding unnecessary database permissions.

Using managed identity also removes the need to store a SQL username or password in the Function App configuration.

---

## Azure Key Vault

Azure Key Vault stores the API authentication key.

The API retrieves the secret using:

- `DefaultAzureCredential`
- `SecretClient`

The API does not contain the real API key directly in the source code.

The Logic App also uses managed identity to retrieve the API key from Key Vault before calling the validation endpoint.

This allows the API key to be changed in Key Vault without hard-coding the new value into the workflow.

---

## Logic App Automation

The Azure Logic App automatically performs player validation.

The workflow performs the following steps:

1. The workflow starts using its configured trigger.
2. The Logic App retrieves the API key from Azure Key Vault using managed identity.
3. The Logic App sends an authenticated PATCH request to `/api/players/validate`.
4. The workflow records whether the API request succeeded or failed.
5. An email notification reports the result.

Both successful and failed workflow paths were tested.

The failure path was tested by temporarily using an invalid validation URL. The failed API call still triggered a failure email notification.

Sensitive workflow inputs and outputs were protected so the API key does not appear in the run history.

---

## Batch Validation

The validation endpoint is:

`PATCH /api/players/validate`

The rule checks every stored player.

If:

`number < 0`

or:

`number > 99`

then:

`active = false`

Example:

Before validation:

{
  "name": "Validation Final Test",
  "number": 150,
  "active": true
}

After validation:

{
  "name": "Validation Final Test",
  "number": 150,
  "active": false
}

A player with a valid jersey number keeps its original state.

The validation response includes:

- `updatedCount`
- `timestamp`

This allows the caller to identify how many records changed and when the validation occurred.

---

## Application Insights

Application Insights is used to monitor the deployed application.

Monitoring includes:

- API requests
- API failures
- exceptions
- custom events
- dependency calls
- Live Metrics

The application creates the custom event:

`ValidationTriggered`

when player validation runs.

Application Insights testing also showed:

- live request activity
- a failed SQL request and exception
- Key Vault dependency activity
- custom validation telemetry

This provides information that can be used to investigate API or validation problems.

---

## Azure Dashboard

The custom Azure Dashboard is named:

`FinalProject-Arber`

It includes all five required monitoring categories.

### API Health

Shows API request activity from Azure Functions and Application Insights.

### Storage

Shows Azure SQL performance information.

### Security

Shows Azure Key Vault activity.

### Automation

Shows Azure Logic App execution information.

### Custom

Uses a KQL query to show validation events.

Example custom event query:

customEvents
| where name == "ValidationTriggered"
| summarize ValidationRuns = count() by bin(timestamp, 1h)
| order by timestamp desc

---

## Frontend Website

The project includes a presentation website in:

`nfl-player-tracker-website/`

The website demonstrates the following API operations:

- GET
- POST
- PUT
- PATCH
- DELETE

The website also contains a request inspector that displays API activity and JSON responses.

The browser does not contain the API key.

Instead, the website uses a local Python proxy.

The proxy reads the API key from an environment variable and adds the `x-api-key` header before forwarding the request to Azure.

Website flow:

Browser  
→ Local Python Proxy  
→ Azure Function API  
→ Azure SQL

To run the website:

1. Open the website folder.

2. Set the API key in the Terminal:

`export NFL_API_KEY='YOUR_API_KEY'`

3. Start the proxy:

`python3 demo_server.py`

4. Open:

`http://127.0.0.1:8080`

The API key is never stored inside `app.js` or delivered to the browser.

---

## Bruno API Collection

A Bruno API collection is included for API testing.

The collection contains:

- GET All Players
- POST Create Player
- PUT Update Player
- PATCH Validate Players
- DELETE Player
- GET Unauthorized Test
- POST Invalid Input Test
- PUT Missing Player Test

The Bruno collection demonstrates both successful API operations and error handling.

### Successful Tests

- GET returns `200 OK`
- POST returns `201 Created`
- PUT returns `200 OK`
- PATCH returns `200 OK`
- DELETE returns `200 OK`

### Error Tests

- Missing API key returns `401 Unauthorized`
- Missing POST information returns `400 Bad Request`
- Updating a missing player returns `404 Not Found`

The real Bruno Azure environment file is excluded from Git.

The repository contains:

`AZURE.example.yml`

as a safe configuration example.

The real API key is not included.

---

## Bruno Scripts

The Bruno collection also contains scripts that automate part of the testing process.

### POST Script

After a player is created, the POST response script retrieves the new player ID and saves it as:

`playerId`

Example purpose:

POST creates a player  
→ Bruno reads the returned ID  
→ Bruno stores the ID in the environment

The PUT and DELETE requests then use:

`{{playerId}}`

instead of requiring the ID to be entered manually.

### GET Verification Script

The GET test reads the saved `playerId` and searches the returned player list.

The test passes when the player created by POST exists in the GET response.

This provides automatic verification that the player was successfully stored and retrieved.

---

## Local Setup

Install the Python dependencies:

`pip install -r requirements.txt`

Use:

`local.settings.example.json`

as the configuration template.

Copy it to:

`local.settings.json`

and update the local Azure values.

The real `local.settings.json` file is excluded from Git.

For local Azure authentication:

`az login`

Start Azure Functions locally:

`func start`

---

## Example Local Configuration

The repository contains:

`local.settings.example.json`

This file uses placeholders instead of credentials.

Example configuration:

{
  "IsEncrypted": false,
  "Values": {
    "AzureWebJobsStorage": "",
    "FUNCTIONS_WORKER_RUNTIME": "python",
    "SQL_CONNECTION_STRING": "Server=YOUR_SERVER.database.windows.net;Database=YOUR_DATABASE;Authentication=ActiveDirectoryDefault;Encrypt=yes;TrustServerCertificate=no;",
    "KEY_VAULT_URL": "https://YOUR-KEY-VAULT.vault.azure.net/"
  }
}

---

## Project Files

NFLPlayerTracker/

- `function_app.py`
  - Azure Functions API routes
  - API authentication
  - validation endpoint
  - Application Insights custom telemetry

- `repository.py`
  - Azure SQL database operations
  - create
  - read
  - update
  - delete
  - validation

- `requirements.txt`
  - Python dependencies

- `host.json`
  - Azure Functions configuration

- `local.settings.example.json`
  - safe local configuration example

- `test_keyvault.py`
  - Key Vault retrieval test

- `nfl-player-tracker-website/`
  - frontend presentation website
  - local Python API proxy

- `cy 421 final/NFL Player Tracker/`
  - Bruno API collection
  - Bruno tests
  - Bruno scripts
  - safe environment example

- `README.md`
  - project documentation

---

## Security

Credentials are not stored directly in the source code.

The repository excludes sensitive files such as:

- `local.settings.json`
- `.env` files
- virtual environments
- Python cache files
- real Bruno environment files
- API key values
- SQL passwords

Azure Key Vault stores the API key securely.

Managed identity is used for Azure SQL access and Logic App Key Vault access.

This reduces the number of credentials that need to be stored or manually managed.

---

## Governance

### API Key Management

Risk:

API credentials could be exposed in source code, workflow definitions, or configuration files.

Implementation:

The API key is stored in Azure Key Vault.

The Azure Function retrieves the key using `DefaultAzureCredential`.

The Logic App retrieves the same key using managed identity.

This allows the key to be rotated in Key Vault without placing the secret directly in the source code or Logic App definition.

Evidence includes:

- Azure Key Vault
- Key Vault retrieval code
- Logic App Get Secret step
- secured Logic App inputs and outputs

### Role Separation and Least Privilege

Risk:

An application identity could receive more database access than it needs.

Implementation:

The Azure Function App uses managed identity to access Azure SQL.

The database identity is configured as an external user with only:

- `db_datareader`
- `db_datawriter`

These permissions are enough for the API to perform CRUD and validation operations without giving the Function App unnecessary administrative permissions.

---

## Testing

Final testing was performed against the Azure-hosted API.

Testing included:

- successful POST
- successful GET
- successful PUT
- successful DELETE
- persistence after Function App restart
- missing player 404
- valid API key
- invalid or missing API key 401
- invalid POST request 400
- batch validation before and after records
- validation `updatedCount`
- Logic App successful run
- Logic App failed run
- success email notification
- failure email notification
- Application Insights Live Metrics
- custom event
- exception
- dependency call
- Azure Dashboard
- Bruno API tests
- Bruno automated scripts
- frontend website testing

---

## Optional Frontend Enhancement

The project includes a frontend interface as an additional enhancement.

The interface provides a visual way to demonstrate the REST API while keeping the API key out of browser-delivered code.

The website supports:

- viewing players
- creating players
- updating players
- validating players
- deleting players
- viewing API responses

This provides a presentation-friendly interface in addition to Bruno and direct API testing.

---

## Course

CY 421 Cloud Computing  
Fall 2026

Final Project:

Cloud-Native REST API – Production Enhancements

## Deployment

The Azure Function API was deployed to Azure using Azure Functions Core Tools.

Deployment command:

`func azure functionapp publish nfl-player-tracker-arber`

Azure resources such as Azure SQL Database, Key Vault, Logic App, Application Insights, and the Azure Dashboard were configured in Azure.

No ARM, Bicep, or GitHub Actions deployment workflow was used for the final deployment.


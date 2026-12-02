const playerTable = document.getElementById("playerTable");
const apiStatus = document.getElementById("apiStatus");
const message = document.getElementById("message");

const createForm = document.getElementById("createForm");
const playerName = document.getElementById("playerName");
const playerTeam = document.getElementById("playerTeam");
const playerPosition = document.getElementById("playerPosition");
const playerNumber = document.getElementById("playerNumber");

const editDialog = document.getElementById("editDialog");
const editForm = document.getElementById("editForm");
const editPlayerId = document.getElementById("editPlayerId");
const editTeam = document.getElementById("editTeam");
const editNumber = document.getElementById("editNumber");

const validationCount = document.getElementById("validationCount");
const validationTime = document.getElementById("validationTime");

const lastMethod = document.getElementById("lastMethod");
const lastEndpoint = document.getElementById("lastEndpoint");
const lastStatus = document.getElementById("lastStatus");
const responseOutput = document.getElementById("responseOutput");


function showMessage(text, error = false) {
    message.textContent = text;

    if (error) {
        message.classList.add("error");
    } else {
        message.classList.remove("error");
    }
}


function setApiStatus(text) {
    apiStatus.textContent = text;
}


function setButtonLoading(button, loading, loadingText) {

    if (!button) {
        return;
    }

    if (loading) {

        button.dataset.originalText =
            button.textContent;

        button.disabled = true;

        button.textContent =
            loadingText;

    } else {

        button.disabled = false;

        if (button.dataset.originalText) {
            button.textContent =
                button.dataset.originalText;
        }

    }

}


function showApiResponse(method, endpoint, status, data) {

    lastMethod.textContent =
        method;

    lastEndpoint.textContent =
        endpoint;

    lastStatus.textContent =
        status;

    responseOutput.textContent =
        JSON.stringify(
            data,
            null,
            2
        );

}


async function apiRequest(
    endpoint,
    options = {},
    showResponse = true
) {

    const method =
        options.method || "GET";


    const response =
        await fetch(
            endpoint,
            {
                headers: {
                    "Content-Type":
                        "application/json"
                },

                ...options
            }
        );


    const text =
        await response.text();


    let data;

    try {

        data =
            text
                ? JSON.parse(text)
                : {};

    } catch {

        data = {
            raw: text
        };

    }


    if (showResponse) {

        showApiResponse(
            method,
            endpoint,
            `${response.status} ${response.statusText}`,
            data
        );

    }


    if (!response.ok) {

        throw new Error(
            data.error ||
            `Request failed with status ${response.status}`
        );

    }


    return data;

}


function renderPlayers(players) {

    playerTable.innerHTML = "";


    players.forEach(player => {

        const row =
            document.createElement("tr");


        const statusClass =
            player.active
                ? "active"
                : "inactive";


        const statusText =
            player.active
                ? "Active"
                : "Inactive";


        row.innerHTML = `

            <td>
                ${player.id}
            </td>

            <td>
                ${player.name}
            </td>

            <td>
                ${player.team}
            </td>

            <td>
                ${player.position}
            </td>

            <td>
                ${player.number}
            </td>

            <td class="${statusClass}">
                ${statusText}
            </td>

            <td>

                <button
                    onclick='openEdit(${JSON.stringify(player)})'
                >
                    PUT
                </button>

                <button
                    onclick='deletePlayer(
                        ${player.id},
                        ${JSON.stringify(player.name)},
                        this
                    )'
                >
                    DELETE
                </button>

            </td>

        `;


        playerTable.appendChild(row);

    });

}


async function loadPlayers(showResponse = false) {

    setApiStatus(
        "Checking API..."
    );


    try {

        const players =
            await apiRequest(
                "/api/players",
                {
                    method:
                        "GET"
                },
                showResponse
            );


        setApiStatus(
            "Azure API Online"
        );


        renderPlayers(
            players
        );


        return players;

    } catch (firstError) {

        console.log(
            "First API request failed. Retrying..."
        );


        setApiStatus(
            "Retrying API..."
        );


        await new Promise(
            resolve =>
                setTimeout(
                    resolve,
                    1500
                )
        );


        try {

            const players =
                await apiRequest(
                    "/api/players",
                    {
                        method:
                            "GET"
                    },
                    showResponse
                );


            setApiStatus(
                "Azure API Online"
            );


            renderPlayers(
                players
            );


            return players;

        } catch (secondError) {

            setApiStatus(
                "API Unavailable"
            );


            playerTable.innerHTML = `

                <tr>

                    <td colspan="7">

                        Could not load players.

                    </td>

                </tr>

            `;


            showMessage(
                secondError.message,
                true
            );

        }

    }

}


// GET

async function runGet() {

    const button =
        event.target;


    setButtonLoading(
        button,
        true,
        "Loading..."
    );


    showMessage(
        "Retrieving players from Azure SQL..."
    );


    try {

        await loadPlayers(
            true
        );


        showMessage(
            "GET completed successfully."
        );

    } finally {

        setButtonLoading(
            button,
            false
        );

    }

}


// POST

createForm.addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();


        const button =
            createForm.querySelector(
                'button[type="submit"]'
            );


        const newPlayer = {

            name:
                playerName.value.trim(),

            team:
                playerTeam.value.trim(),

            position:
                playerPosition.value.trim(),

            number:
                Number(
                    playerNumber.value
                ),

            active:
                true

        };


        setButtonLoading(
            button,
            true,
            "Creating..."
        );


        showMessage(
            "Creating player in Azure SQL..."
        );


        try {

            const result =
                await apiRequest(
                    "/api/players",
                    {

                        method:
                            "POST",

                        body:
                            JSON.stringify(
                                newPlayer
                            )

                    },
                    true
                );


            showMessage(
                `POST successful. Player created with ID ${result.id}.`
            );


            createForm.reset();


            await loadPlayers(
                false
            );

        } catch (error) {

            showMessage(
                error.message,
                true
            );

        } finally {

            setButtonLoading(
                button,
                false
            );

        }

    }
);


// PUT

function openEdit(player) {

    editPlayerId.value =
        player.id;

    editTeam.value =
        player.team;

    editNumber.value =
        player.number;


    editDialog.showModal();

}


function closeEdit() {

    editDialog.close();

}


editForm.addEventListener(
    "submit",
    async function(event) {

        event.preventDefault();


        const button =
            editForm.querySelector(
                'button[type="submit"]'
            );


        const id =
            editPlayerId.value;


        const updatedPlayer = {

            team:
                editTeam.value.trim(),

            number:
                Number(
                    editNumber.value
                )

        };


        setButtonLoading(
            button,
            true,
            "Updating..."
        );


        showMessage(
            `Updating player ${id} in Azure SQL...`
        );


        try {

            await apiRequest(
                `/api/players/${id}`,
                {

                    method:
                        "PUT",

                    body:
                        JSON.stringify(
                            updatedPlayer
                        )

                },
                true
            );


            editDialog.close();


            showMessage(
                `PUT successful. Player ${id} was updated.`
            );


            await loadPlayers(
                false
            );

        } catch (error) {

            showMessage(
                error.message,
                true
            );

        } finally {

            setButtonLoading(
                button,
                false
            );

        }

    }
);


// PATCH

async function runPatch() {

    const button =
        event.target;


    setButtonLoading(
        button,
        true,
        "Validating..."
    );


    showMessage(
        "Running player validation..."
    );


    try {

        const result =
            await apiRequest(
                "/api/players/validate",
                {
                    method:
                        "PATCH"
                },
                true
            );


        validationCount.textContent =
            result.updatedCount;


        validationTime.textContent =
            new Date(
                result.timestamp
            ).toLocaleString();


        showMessage(
            `PATCH successful. ${result.updatedCount} player(s) changed.`
        );


        await loadPlayers(
            false
        );

    } catch (error) {

        showMessage(
            error.message,
            true
        );

    } finally {

        setButtonLoading(
            button,
            false
        );

    }

}


// DELETE

async function deletePlayer(
    id,
    name,
    button
) {

    const confirmed =
        confirm(
            `Are you sure you want to delete ${name}?`
        );


    if (!confirmed) {
        return;
    }


    setButtonLoading(
        button,
        true,
        "Deleting..."
    );


    showMessage(
        `Deleting ${name} from Azure SQL...`
    );


    try {

        await apiRequest(
            `/api/players/${id}`,
            {
                method:
                    "DELETE"
            },
            true
        );


        showMessage(
            `DELETE successful. ${name} was removed.`
        );


        await loadPlayers(
            false
        );

    } catch (error) {

        showMessage(
            error.message,
            true
        );

        setButtonLoading(
            button,
            false
        );

    }

}


// Scroll to POST form

function scrollToCreate() {

    document
        .getElementById(
            "createSection"
        )
        .scrollIntoView(
            {
                behavior:
                    "smooth"
            }
        );

}


// PUT help

function showPutHelp() {

    showMessage(
        "Use the PUT button next to any player in the table."
    );

}


// DELETE help

function showDeleteHelp() {

    showMessage(
        "Use the DELETE button next to any player in the table."
    );

}


// Load players when website opens

loadPlayers(false);
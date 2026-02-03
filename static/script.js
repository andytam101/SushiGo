const ADDRESS = "http://localhost:5000"

let p1Ready = false
let p2Ready = false


const updateStatus = () => {
    const p1_elem = document.getElementById('p1-status')
    const p2_elem = document.getElementById('p2-status')
    if (p1Ready) {
        p1_elem.innerHTML = 'Ready'
        p1_elem.classList.add("text-success")
        p1_elem.classList.remove('text-danger')
    } else {
        p1_elem.innerHTML = 'Not Ready'
        p1_elem.classList.add("text-danger")
        p1_elem.classList.remove('text-success')
    }

    if (p2Ready) {
        p2_elem.innerHTML = 'Ready'
        p2_elem.classList.add("text-success")
        p2_elem.classList.remove('text-danger')
    } else {
        p2_elem.innerHTML = 'Not Ready'
        p2_elem.classList.add("text-danger")
        p2_elem.classList.remove('text-success')
    }
}


const cardTypes = [
    "Tempura",
    "Sashimi",
    "Dumpling",
    "Maki 3 Rolls",
    "Maki 2 Rolls",
    "Maki 1 Roll",
    "Salmon Nigiri",
    "Squid Nigiri",
    "Egg Nigiri",
    "Pudding",
    "Wasabi",
    "Chopsticks"
];


// Get all the buttons
const decreaseButtons = document.querySelectorAll('.btn-danger');
const increaseButtons = document.querySelectorAll('.btn-success');

let wasabi = false


const toggleWasabi = () => {
    wasabi = !wasabi
    const wasabiBtn = document.getElementById("wasabi-btn")

    if (wasabi) {
        wasabiBtn.classList.add("btn-success")
        wasabiBtn.classList.remove("btn-light")
    } else {
        wasabiBtn.classList.add("btn-light")
        wasabiBtn.classList.remove("btn-success")
    }
}

// Add event listeners to decrease buttons
decreaseButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
        const input = btn.nextElementSibling;
        const currentValue = parseInt(input.value) || 0;
        if (currentValue > 0) {
            input.value = currentValue - 1;
        }
    });
});

// Add event listeners to increase buttons
increaseButtons.forEach((btn) => {
    btn.addEventListener('click', () => {
        const input = btn.previousElementSibling;
        const currentValue = parseInt(input.value) || 0;
        input.value = currentValue + 1;
    });
});


const displayMove = move => {
    document.getElementById("ai-move").innerHTML = move
}


const move = () => {
    const moveStr = document.getElementById("opp-move").value
    console.log(moveStr)
    const data = {
        "move": moveStr,
        "wasabi": wasabi
    }
    document.getElementById('opp-move').value = ""

    fetch('./move', {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(data)
    }).then(response => response.json()).then(
        json => {
            console.log(json)
            if ("move" in json) {
                displayMove(json["move"])
            }
        }
    )
}


const submit = () => {
    const data = {
        player: (!p1Ready) ? 1 : 2,
        cards: collect()
    }

    const url = `./setHand`
    document.getElementById('opp-move').value = ""
    fetch(url, {
        method: "POST",
        headers: {
            "Content-Type": "application/json",
        },
        body: JSON.stringify(data)
    }).then(response => response.json()).then(
        json => {
            console.log(json)
            const status = json["status"]
            if (status) {
                if (p1Ready) {
                    p2Ready = true
                } else {
                    p1Ready = true
                }
                for (let i = 0; i < 12; i++) {
                    document.getElementById(`num-${i}`).value = 0
                }
            }
            updateStatus()
            if ("move" in json) {
                displayMove(json["move"])
            }
        }
    )
}

function collect() {
    const counts = cardTypes.map((_, i) => {
        return Number(document.getElementById(`num-${i}`).value);
    });
    return counts
}

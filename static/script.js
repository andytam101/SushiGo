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

const container = document.getElementById("cards");

cardTypes.forEach((card, i) => {
    const row = document.createElement("div");
    row.className = "card-row";
    row.innerHTML = `
        <label>${card}</label>
        <input type="number" min="0" value="0" id="card-${i}">
    `;
    container.appendChild(row);
});

const submit = () => {

}

function collect() {
    const counts = cardTypes.map((_, i) => {
        return Number(document.getElementById(`card-${i}`).value);
    });

    document.getElementById("output").textContent =
        "Card counts array:\n" + JSON.stringify(counts, null, 2);
}

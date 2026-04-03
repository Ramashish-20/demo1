// When user clicks a design style card
function selectStyle(card) {

    // remove selection from all cards
    document.querySelectorAll('.style-card')
        .forEach(c => c.classList.remove('selected'));

    // highlight selected card
    card.classList.add('selected');

    // get style name from card
    const styleName = card.querySelector("h3").innerText;

    // save style
    localStorage.setItem("selectedStyle", styleName);

    // go to preferences page
    window.location.href = "preferences.html";
}


// show how it works section (if used)
function showHowItWorks() {
    const section = document.getElementById("howItWorks");
    section.classList.remove("hidden");
    section.scrollIntoView({ behavior: "smooth" });
}
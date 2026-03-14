function toggleGarant(radio) {
  document.getElementById("garantSection").style.display =
    radio.value === "oui" ? "block" : "none";
}

function calcRevenu() {
  const salaire = parseFloat(document.getElementById("salaireNet").value) || 0;
  const autres  = parseFloat(document.getElementById("autresRevenus").value) || 0;
  const total   = salaire + autres;
  document.getElementById("revenuTotal").value = total > 0 ? total : "";
}

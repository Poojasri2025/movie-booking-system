const seatChecks = document.querySelectorAll('input[name="selected_seats"]');
const snackQty = document.querySelectorAll('.snack-qty');
const seatTotalEl = document.getElementById('seatTotal');
const snackTotalEl = document.getElementById('snackTotal');
const parkingTotalEl = document.getElementById('parkingTotal');
const seatTotalMobileEl = document.getElementById('seatTotalMobile');
const snackTotalMobileEl = document.getElementById('snackTotalMobile');
const parkingTotalMobileEl = document.getElementById('parkingTotalMobile');
const selectedSeatsLabel = document.getElementById('selectedSeatsLabel');
const comboSuggestion = document.getElementById('comboSuggestion');
const parkingToggle = document.getElementById('parkingToggle');
const parkingEstimate = document.getElementById('parkingEstimate');
const vehicleType = document.getElementById('vehicleType');
const parkingFields = document.getElementById('parkingFields');

function getParkingFee(){
  if (!parkingToggle || !parkingToggle.checked) return 0;
  const map = {bike: 30, car: 80, suv: 120};
  return map[(vehicleType?.value || "").toLowerCase()] || 50;
}
function updateParkingUI(){
  if (!parkingFields || !parkingEstimate) return;
  const active = parkingToggle && parkingToggle.checked;
  parkingFields.style.display = active ? 'grid' : 'none';
  parkingEstimate.textContent = `Parking fee: Rs. ${getParkingFee().toFixed(2)}`;
}
function updateTotals(){
  let seatTotal = 0;
  let selectedSeats = [];
  seatChecks.forEach(cb => {
    if(cb.checked){
      seatTotal += parseFloat(cb.dataset.price || 0);
      selectedSeats.push(cb.dataset.seatCode || cb.value);
    }
  });

  let snackTotal = 0;
  let chosenSnacks = [];
  snackQty.forEach(inp => {
    const qty = parseInt(inp.value || 0);
    snackTotal += parseFloat(inp.dataset.price || 0) * qty;
    if (qty > 0) chosenSnacks.push(inp.dataset.snackName || "");
  });

  const parkingFee = getParkingFee();

  if(seatTotalEl) seatTotalEl.textContent = seatTotal.toFixed(2);
  if(snackTotalEl) snackTotalEl.textContent = snackTotal.toFixed(2);
  if(parkingTotalEl) parkingTotalEl.textContent = parkingFee.toFixed(2);
  if(seatTotalMobileEl) seatTotalMobileEl.textContent = seatTotal.toFixed(2);
  if(snackTotalMobileEl) snackTotalMobileEl.textContent = snackTotal.toFixed(2);
  if(parkingTotalMobileEl) parkingTotalMobileEl.textContent = parkingFee.toFixed(2);
  if(selectedSeatsLabel) selectedSeatsLabel.textContent = `Selected Seats: ${selectedSeats.length ? selectedSeats.join(", ") : "none"}`;

  if (comboSuggestion) {
    const hasPopcorn = chosenSnacks.some(name => name.toLowerCase().includes("popcorn"));
    const hasDrink = chosenSnacks.some(name => name.toLowerCase().includes("drink"));
    comboSuggestion.textContent = (hasPopcorn && !hasDrink)
      ? "Combo idea: Add a cold drink to complete your popcorn combo"
      : "Combo idea: Add Popcorn + Drink for a better theatre combo";
  }
  updateParkingUI();
}
seatChecks.forEach(cb => cb.addEventListener('change', updateTotals));
snackQty.forEach(inp => inp.addEventListener('input', updateTotals));
if (parkingToggle) parkingToggle.addEventListener('change', updateTotals);
if (vehicleType) vehicleType.addEventListener('change', updateTotals);

window.addEventListener("DOMContentLoaded", () => {
  const input = document.getElementById("discountCodeInput");
  const reward = sessionStorage.getItem("quizRewardCode");
  if (input && reward && !input.value) input.value = reward;
  updateTotals();
});

let seconds = 5 * 60;
const timer = document.getElementById('timer');
if(timer){
  setInterval(() => {
    seconds = Math.max(0, seconds - 1);
    const m = String(Math.floor(seconds / 60)).padStart(2,'0');
    const s = String(seconds % 60).padStart(2,'0');
    timer.textContent = `Seat hold timer: ${m}:${s}`;
  }, 1000);
}

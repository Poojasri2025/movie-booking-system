function toggleThemeMode(){
  const html = document.documentElement;
  const current = html.getAttribute("data-theme") || "dark";
  const next = current === "dark" ? "light" : "dark";
  html.setAttribute("data-theme", next);
  localStorage.setItem("cineverse-theme", next);
}
(function initThemeMode(){
  const saved = localStorage.getItem("cineverse-theme");
  if(saved){
    document.documentElement.setAttribute("data-theme", saved);
  }
})();

function setShowReminder(movieName, showTime){
  const message = `${movieName} reminder set for ${showTime}`;
  if ("Notification" in window) {
    Notification.requestPermission().then(permission => {
      if (permission === "granted") {
        new Notification("CineVerse Reminder", { body: message });
      } else {
        alert(message);
      }
    });
  } else {
    alert(message);
  }
}



function launchMovieQuiz(movieTitle){
  const answer = prompt(`Quiz time for ${movieTitle}!\nType MOVIE to unlock a demo discount code.`);
  if (answer && answer.trim().toUpperCase() === "MOVIE") {
    sessionStorage.setItem("quizRewardCode", "SAVE10");
    const input = document.getElementById("discountCodeInput");
    if (input) input.value = "SAVE10";
    alert("Quiz reward unlocked! SAVE10 has been applied for booking.");
  } else if (answer !== null) {
    alert("Nice try. Demo answer is MOVIE.");
  }
}

function prepareTicketAnimation(){
  sessionStorage.setItem("ticketAnimation", "1");
}

function runTicketAnimation(){
  const card = document.getElementById("ticketCard");
  if (card && sessionStorage.getItem("ticketAnimation")) {
    card.classList.add("run");
    sessionStorage.removeItem("ticketAnimation");
  }
}

function startVoiceSnackAssist(){
  const Speech = window.SpeechRecognition || window.webkitSpeechRecognition;
  const status = document.getElementById("voiceSnackStatus");
  if (!Speech) {
    if (status) status.textContent = "Voice snack assistant not supported";
    alert("Voice assistant is not supported in this browser.");
    return;
  }
  const recognition = new Speech();
  recognition.lang = "en-US";
  recognition.start();
  if (status) status.textContent = "Listening for snack request...";
  recognition.onresult = function(event){
    const transcript = event.results[0][0].transcript.toLowerCase();
    if (status) status.textContent = `Heard: ${transcript}`;
    const inputs = document.querySelectorAll('.snack-qty');
    let matched = false;
    inputs.forEach(inp => {
      const snackName = (inp.dataset.snackName || "").toLowerCase();
      if (transcript.includes("popcorn") && snackName.includes("popcorn")) {
        inp.value = 1;
        inp.dispatchEvent(new Event('input'));
        matched = true;
      }
      if (transcript.includes("drink") && snackName.includes("drink")) {
        inp.value = 1;
        inp.dispatchEvent(new Event('input'));
        matched = true;
      }
      if (transcript.includes("nachos") && snackName.includes("nachos")) {
        inp.value = 1;
        inp.dispatchEvent(new Event('input'));
        matched = true;
      }
    });
    if (!matched) {
      alert("Voice assistant heard you, but no matching snack was found.");
    }
  };
  recognition.onerror = function(){
    if (status) status.textContent = "Voice snack assistant failed";
  };
}

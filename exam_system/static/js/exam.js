let examTimer, remainingTime, examSessionId;
let warningShown = false;
let tabSwitchCount = 0;

// Prevent tab switching
function startExamTimer(seconds, sessionId) {
  let remainingTime = seconds;
  const examSessionId = sessionId;

  // Timer DOM element
  const timerElement = document.getElementById('timer');

  // Timer update logic
  function updateTimer() {
    if (remainingTime <= 0) {
      clearInterval(examTimer);
      document.getElementById("examForm").submit(); // Auto-submit
      return;
    }

    // Show warning modal if less than 5 minutes left
    if (remainingTime === 300) {
      const modal = new bootstrap.Modal(document.getElementById("timeWarningModal"));
      modal.show();
    }

    // Format time as HH:MM:SS
    const hours = Math.floor(remainingTime / 3600);
    const minutes = Math.floor((remainingTime % 3600) / 60);
    const seconds = remainingTime % 60;

    timerElement.textContent =
      `${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;

    // Add visual warning class
    if (remainingTime <= 300) {
      timerElement.classList.add("warning");
    }
    if (remainingTime <= 60) {
      timerElement.classList.remove("warning");
      timerElement.classList.add("danger");
    }

    remainingTime--;
  }

  // Initial sync and continuous updates
  function syncWithServer() {
    fetch(`/api/exam-time/${examSessionId}/`)
      .then((res) => res.json())
      .then((data) => {
        if (data.expired) {
          document.getElementById("examForm").submit(); // Force submit if expired
        } else {
          remainingTime = data.remaining_seconds;
        }
      })
      .catch((err) => console.error("Timer sync error:", err));
  }

  // Prevent accidental unload
  window.addEventListener("beforeunload", (e) => {
    if (remainingTime > 0) {
      e.preventDefault();
      e.returnValue = "Leaving will end your exam progress.";
    }
  });

  // Block tab/browser switching
  function blockTabSwitching() {
    document.addEventListener("visibilitychange", () => {
      if (document.hidden) {
        alert("⚠️ Tab switching is not allowed during the exam.");
      }
    });
  }

  updateTimer();
  const examTimer = setInterval(updateTimer, 1000);
  setInterval(syncWithServer, 30000);
  blockTabSwitching();
}


document.addEventListener("visibilitychange", () => {
  if (document.hidden) {
    tabSwitchCount++;
    if (tabSwitchCount >= 2) {
      alert("Exam ended due to multiple tab switches.");
      document.getElementById("examForm").submit(); // Auto-submit exam
    } else {
      alert("❌ Warning: Do not switch tabs!");
    }
  }
});



// --- START EXAM TIMER ---

// --- TIMER LOGIC ---
function updateTimer() {
  if (remainingTime <= 0) {
    clearInterval(examTimer);
    autoSubmitExam();
    return;
  }

  const h = String(Math.floor(remainingTime / 3600)).padStart(2, "0");
  const m = String(Math.floor((remainingTime % 3600) / 60)).padStart(2, "0");
  const s = String(remainingTime % 60).padStart(2, "0");

  const timerDisplay = document.getElementById("timer");
  timerDisplay.textContent = `${h}:${m}:${s}`;

  if (remainingTime <= 300) {
    timerDisplay.classList.add("danger");
    if (!warningShown) {
      showWarningModal();
      warningShown = true;
    }
  } else if (remainingTime <= 600) {
    timerDisplay.classList.add("warning");
  }

  remainingTime--;
}

function startExamSecurity() {
  // 🔐 Request fullscreen ONLY if it's not already in fullscreen
  const elem = document.documentElement;
  if (!document.fullscreenElement && elem.requestFullscreen) {
    elem.requestFullscreen().catch(err => {
      console.warn("❌ Fullscreen failed:", err);
    });
  }

  // 🚫 Block tab switching or minimizing
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      alert("❌ Tab switch or minimizing is not allowed! Your exam may be auto-submitted.");
      // Optionally: Auto-submit the exam
      // autoSubmitExam();
    }
  });

  // 🧭 Optional: Prevent right-click or refresh
  window.addEventListener("contextmenu", e => e.preventDefault()); // Disable right-click
  window.addEventListener("keydown", function (e) {
    if ((e.ctrlKey && e.key === 'r') || e.key === 'F5') {
      e.preventDefault(); // Disable refresh
    }
  });
}

  document.addEventListener("DOMContentLoaded", function () {
  if (document.getElementById("examForm")) {
    initializeExamInterface();
    startExamSecurity();  // 🔐 Call here
  }
});


  // 🔐 Prevent keyboard shortcuts (Alt+Tab, Ctrl+W won't work but this can help a bit)
window.addEventListener("keydown", function (e) {
  const blockedKeys = ['Alt', 'Tab', 'Meta', 'Control'];
  if (blockedKeys.includes(e.key)) {
    alert("❌ Keyboard shortcuts are disabled during the exam.");
    e.preventDefault();
  }
});


function syncWithServer() {
  fetch(`/exam/api/exam-time/${examSessionId}/`)
    .then(response => {
      if (!response.ok) throw new Error('Failed to fetch time');
      return response.json();
    })
    .then(data => {
      if (data.expired) {
        autoSubmitExam();
      } else {
        remainingTime = data.remaining_seconds;
      }
    })
    .catch(error => {
      console.error("Timer sync error:", error);
    });
}

function enterFullscreenThenSubmit(subjectId) {
  const userConfirmed = confirm(
    "⚠️ Exam will begin in fullscreen mode.\n\n- Do not switch tabs or exit fullscreen.\n- Timer will auto-submit your exam.\n\nDo you want to continue?"
  );

  if (!userConfirmed) return;

  const form = document.getElementById(`start-exam-form-${subjectId}`);
  const elem = document.documentElement;

  if (elem.requestFullscreen) {
    // Trigger fullscreen within user gesture and then submit form
    elem.requestFullscreen()
      .then(() => {
        // Wait a short moment to ensure fullscreen is entered before submitting
        setTimeout(() => {
          form.submit();
        }, 200); // Adjust delay if needed
      })
      .catch((err) => {
        alert("❌ Fullscreen permission was denied. Please allow fullscreen access in your browser settings.");
        console.error("Fullscreen Error:", err);
      });
  } else {
    alert("❌ Your browser doesn't support fullscreen mode.");
  }
}




function autoSubmitExam() {
  const form = document.getElementById("examForm");
  if (form) form.submit();
}

function showWarningModal() {
  const modal = new bootstrap.Modal(document.getElementById("timeWarningModal"));
  modal.show();
}

// --- PREVENT TAB SWITCH ---
function blockTabSwitching() {
  document.addEventListener("visibilitychange", () => {
    if (document.hidden) {
      tabSwitchCount++;
      alert("Tab switching is not allowed during the exam!");
      if (tabSwitchCount >= 2) autoSubmitExam();
    }
  });
}

// --- UI Helpers ---
function updateQuestionStatus(qno) {
  const icon = document.querySelector(`.question-status[data-question="${qno}"] i`);
  const btn = document.querySelector(`.question-nav-btn[data-question="${qno}"]`);
  if (icon) icon.className = "fas fa-circle text-success";
  if (btn) btn.classList.add("answered");
  updateProgress();
}

function updateProgress() {
  const answered = document.querySelectorAll('input[type="radio"]:checked').length;
  const total = document.querySelectorAll(".question-card").length;
  const percent = (answered / total) * 100;
  const bar = document.getElementById("progressBar");
  bar.style.width = `${percent}%`;
  bar.textContent = `${Math.round(percent)}%`;
  bar.className = percent < 30 ? "progress-bar bg-danger" : percent < 70 ? "progress-bar bg-warning" : "progress-bar bg-success";
}

window.startExamTimer = startExamTimer;
window.updateQuestionStatus = updateQuestionStatus;


 





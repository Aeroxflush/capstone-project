function fillExample(code) {
  const input = document.getElementById("stop_code");
  if (!input) return;

  input.value = code;
  input.focus();

  const parent = input.parentElement;
  if (!parent) return;

  parent.classList.add("shadow-sm", "border-primary");
  setTimeout(() => {
    parent.classList.remove("shadow-sm", "border-primary");
  }, 200);
}

function resetForm() {
  const form = document.getElementById("diagnosisForm");
  if (!form) return;

  form.reset();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// --- CSV ---
async function fetchCSVData() {
  try {
    const response = await fetch(csvPath);
    if (!response.ok) throw new Error(`HTTP ${response.status}`);

    const text = await response.text();

    return text
      .split("\n")                // pisah per baris
      .map(line => line.trim())
      .filter(line => line && !line.toLowerCase().startsWith("stop_code"))
      .map(line => line.split(";")[0]) // ambil kolom pertama
      .filter(code => code);

  } catch (err) {
    console.error("CSV Error:", err);
    return [];
  }
}


function shuffleArray(arr) {
  const array = [...arr];
  for (let i = array.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1));
    [array[i], array[j]] = [array[j], array[i]];
  }
  return array;
}

async function initSuggestions() {
  const container = document.getElementById("suggestion-wrapper");
  if (!container) return;

  const allCodes = await fetchCSVData();
  if (!allCodes.length) return;

  console.log("CSV Loaded:", allCodes);

  const selectedCodes = shuffleArray(allCodes).slice(0, 4);
  container.innerHTML = "";

  selectedCodes.forEach(code => {
    const col = document.createElement("div");
    col.className = "col-6";

    const badge = document.createElement("span");
    badge.className =
      "badge bg-light text-dark border cursor-pointer w-100 font-monospace";
    badge.textContent = code;
    badge.onclick = () => fillExample(code);

    col.appendChild(badge);
    container.appendChild(col);
  });
}

document.addEventListener("DOMContentLoaded", async () => {
  await initSuggestions();

  const input = document.getElementById("stop_code");
  if (input) {
    input.addEventListener("input", function () {
      this.value = this.value.toUpperCase().replace(/\s+/g, "_");
    });

    input.addEventListener("focus", () =>
      input.parentElement?.classList.add("shadow-sm")
    );
    input.addEventListener("blur", () =>
      input.parentElement?.classList.remove("shadow-sm")
    );
  }

  const form = document.getElementById("diagnosisForm");
  if (form) {
    form.addEventListener("submit", () => {
      document.getElementById("loadingSpinner")?.classList.remove("d-none");
      form.querySelector('button[type="submit"]')?.setAttribute("disabled", true);
    });
  }
});

 function fillExample(code) {
    document.getElementById("stop_code").value = code;
    document.getElementById("stop_code").focus();
  }

  function resetForm() {
    document.getElementById("diagnosisForm").reset();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  // Loading spinner
  document
    .getElementById("diagnosisForm")
    .addEventListener("submit", function () {
      const spinner = document.getElementById("loadingSpinner");
      const button = this.querySelector('button[type="submit"]');
      spinner.classList.remove("d-none");
      button.disabled = true;
    });

  // Auto-uppercase and replace spaces with underscores
  document.getElementById("stop_code").addEventListener("input", function (e) {
    this.value = this.value.toUpperCase().replace(/ /g, "_");
  });

  // Add some interactive effects
  document.addEventListener("DOMContentLoaded", function () {
    const input = document.getElementById("stop_code");
    input.addEventListener("focus", function () {
      this.parentElement.classList.add("shadow-sm");
    });
    input.addEventListener("blur", function () {
      this.parentElement.classList.remove("shadow-sm");
    });
  });
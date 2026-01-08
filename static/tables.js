$(document).ready(function () {
      $("#datasetTable").DataTable({
        responsive: true,
        pageLength: 5,
        lengthMenu: [
            [5, 15, 25, -1],
            [5, 15, 25, "Semua"],
        ],
        scrollY: "500px",
        scrollX: true,
        scrollCollapse: true,
        paging: true,
        fixedHeader: true,
        ordering: false,
        language: {
          search: "Cari:",
          lengthMenu: "Tampilkan _MENU_ records",
          info: "Halaman _START_ sampai _END_",
          paginate: {
            previous: "‹",
            next: "›",
          },
        },
      });
    });

    $(document).ready(function () {
      $("#historyTable").DataTable({
        responsive: true,
        pageLength: 5,
        lengthMenu: [
            [10, 15, 25, -1],
            [10, 15, 25, "Semua"],
        ],
        scrollY: "500px",
        scrollX: true,
        scrollCollapse: true,
        paging: true,
        fixedHeader: true,
        ordering: false,
        lengthChange: false,
        language: {
          search: "Cari:",
          info: "Halaman _START_ sampai _END_",
          paginate: {
            previous: "‹",
            next: "›",
          },
        },
      });
    });

function showDetail(
      idPel,
      namaPel,
      kronologi,
      stopCode,
      penyebab,
      keparahan,
      deskripsi,
      confidence,
      waktu
    ) {
      
      document.getElementById("id_pel").textContent = idPel;
      document.getElementById("nama_pel").textContent = namaPel;
      document.getElementById("txt_kronologi").textContent = kronologi;
      
      document.getElementById("detailStopCode").textContent = stopCode;
      document.getElementById("detailPenyebab").textContent = penyebab;
      document.getElementById("detailKeparahan").innerHTML =
        getSeverityBadge(keparahan);
      document.getElementById("detailDeskripsi").textContent = deskripsi;
      document.getElementById("detailConfidence").innerHTML =
        getConfidenceBadge(parseInt(confidence));
  
      const date = new Date(waktu.replace(" ", "T"));
      document.getElementById("detailWaktu").textContent =
            date.toLocaleString("id-ID", {
            day: "2-digit",
            month: "2-digit",
            year: "numeric",
            hour: "2-digit",
            minute: "2-digit",
            second: "2-digit",
      });
      document.getElementById("detailStopCode").classList.add("fs-6");
      document.getElementById("detailPenyebab").classList.add("fw-semibold");
      
      // Untuk history.html
      document.getElementById("detailEmpty").classList.add("d-none");
      document.getElementById("detailContent").classList.remove("d-none");
      const panel = document.getElementById("detailPanel");
      panel.classList.remove("d-none", "animate__fadeOut");
      panel.classList.add("animate__fadeIn");

      panel.scrollIntoView({ behavior: "smooth", block: "start" });
    }

    function getSeverityBadge(severity) {
      if (severity === "Critical") {
        return '<span class="badge bg-danger fs-6">Critical</span>';
      } else if (severity === "High") {
        return '<span class="badge bg-warning fs-6">High</span>';
      } else if (severity === "Medium") {
        return '<span class="badge bg-info fs-6">Medium</span>';
      } else {
        return '<span class="badge bg-secondary fs-6">' + severity + "</span>";
      }
    }

    function getConfidenceBadge(confidence) {
      if (confidence >= 90) {
        return `<span class="badge bg-success fs-6 px-3 py-2">
                  <i class="bi bi-shield-check me-1"></i>${confidence}%
                </span>`;
      } else if (confidence >= 70) {
        return `<span class="badge bg-warning fs-6 px-3 py-2">
                  <i class="bi bi-shield-exclamation me-1"></i>${confidence}%
                </span>`;
      } else {
        return `<span class="badge bg-danger fs-6 px-3 py-2">
                  <i class="bi bi-shield-x me-1"></i>${confidence}%
                </span>`;
      }
    }


    // Initialize tooltips
    document.addEventListener("DOMContentLoaded", function () {
      var tooltipTriggerList = [].slice.call(
        document.querySelectorAll('[data-bs-toggle="tooltip"]')
      );
      var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
      });
    });
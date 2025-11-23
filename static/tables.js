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
        pageLength: 10,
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

    function showDetail(
      stopCode,
      penyebab,
      keparahan,
      deskripsi,
      confidence,
      waktu
    ) {
      document.getElementById("detailStopCode").textContent = stopCode;
      document.getElementById("detailPenyebab").textContent = penyebab;
      document.getElementById("detailKeparahan").innerHTML =
        getSeverityBadge(keparahan);
      document.getElementById("detailDeskripsi").textContent = deskripsi;
      document.getElementById("detailConfidence").innerHTML =
        getConfidenceBadge(parseInt(confidence));
      document.getElementById("detailWaktu").textContent = waktu;

      var modal = new bootstrap.Modal(document.getElementById("detailModal"));
      modal.show();
    }

    function getSeverityBadge(severity) {
      if (severity === "Critical") {
        return '<span class="badge bg-danger">Critical</span>';
      } else if (severity === "High" || severity === "Medium") {
        return '<span class="badge bg-warning">' + severity + "</span>";
      } else {
        return '<span class="badge bg-secondary">' + severity + "</span>";
      }
    }

    function getConfidenceBadge(confidence) {
      if (confidence >= 70) {
        return '<span class="badge bg-danger">' + confidence + "%</span>";
      } else {
        return '<span class="badge bg-warning">' + confidence + "%</span>";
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
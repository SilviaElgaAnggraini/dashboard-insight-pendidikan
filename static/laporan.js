$(document).ready(function() {
    var table = $('#tabelLaporan').DataTable({
        pageLength: 15,
        lengthChange: false,
        dom: "<'row mb-3'<'col-md-6'B><'col-md-6'f>>" +
             "<'row'<'col-sm-12'tr>>" +
             "<'row mt-3'<'col-md-5'i><'col-md-7'p>>",
        buttons: [
            { extend: 'excelHtml5', text: '<i class="fa-solid fa-file-excel"></i> Export Excel', className: 'btn btn-excel', title: 'Laporan Data Pendidikan Kemenag' },
            { extend: 'pdfHtml5', text: '<i class="fa-solid fa-file-pdf"></i> Export PDF', className: 'btn btn-pdf', title: 'Laporan Data Pendidikan Kemenag' },
            { extend: 'print', text: '<i class="fa-solid fa-print"></i> Cetak Dokumen', className: 'btn btn-print', title: 'Laporan Data Pendidikan Kemenag' }
        ],
        language: { search: "Pencarian Cepat:" }
    });

    $('#filterTahun').on('change', function () {
        table.column(0).search(this.value).draw();
    });
    
    $('#filterJenjang').on('change', function () {
        table.column(3).search(this.value).draw();
    });
});
$(document).ready(function() {
    $('#tabelUsers').DataTable({ 
        lengthChange: false, 
        language: { search: "Cari Pengguna:" } 
    });
});

// Fungsi untuk melempar data dari tabel ke dalam Modal Edit
function isiDataEdit(id, nama_lengkap, username, role) {
    document.getElementById('edit_id_user').value = id;
    document.getElementById('edit_nama_lengkap').value = nama_lengkap;
    document.getElementById('edit_username').value = username;
    document.getElementById('edit_role').value = role;
}

const btnHamburger = document.getElementById('btnHamburger');
const sidebarMenu = document.getElementById('sidebarMenu');
const sidebarOverlay = document.getElementById('sidebarOverlay');

if (btnHamburger && sidebarOverlay) {
    btnHamburger.addEventListener('click', function() {
        if(sidebarMenu) sidebarMenu.classList.add('show-sidebar');
        sidebarOverlay.classList.add('show-overlay');
    });

    sidebarOverlay.addEventListener('click', function() {
        if(sidebarMenu) sidebarMenu.classList.remove('show-sidebar');
        sidebarOverlay.classList.remove('show-overlay');
    });
}
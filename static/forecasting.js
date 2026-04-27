let chartForecastInstance;
let chartDefisitInstance;

// format angka ribuan
function formatTitik(angka) {
    return angka.toString().replace(/\B(?=(\d{3})+(?!\d))/g, ".");
}

function initCharts(data) {
    const ctxForecast = document.getElementById('chartForecast').getContext('2d');
    const ctxDefisit = document.getElementById('chartDefisit').getContext('2d');

    const labelTahunLengkap = [...data.tahun, ...data.future_years];
    const siswaHistoris = [...data.siswa];
    data.future_years.forEach(() => siswaHistoris.push(null));

    const siswaPrediksi = Array(data.tahun.length - 1).fill(null);
    siswaPrediksi.push(data.siswa[data.siswa.length - 1]); 
    siswaPrediksi.push(...data.future_students);

    const guruHistoris = [...data.guru];
    data.future_years.forEach(() => guruHistoris.push(null));

    chartForecastInstance = new Chart(ctxForecast, {
        type: 'line',
        data: {
            labels: labelTahunLengkap,
            datasets: [
                { label: 'Siswa (Aktual)', data: siswaHistoris, borderColor: '#005b3f', backgroundColor: 'rgba(0, 91, 63, 0.1)', fill: true, tension: 0.4, borderWidth: 3, pointRadius: 4 },
                { label: 'Siswa (Prediksi)', data: siswaPrediksi, borderColor: '#005b3f', borderDash: [5, 5], fill: false, tension: 0.4, borderWidth: 3, pointRadius: 4 },
                { label: 'Guru Eksisting', data: guruHistoris, borderColor: '#FF9500', fill: false, tension: 0.4, borderWidth: 3, pointRadius: 4 }
            ]
        },
        options: { responsive: true, plugins: { legend: { position: 'top' }, tooltip: { mode: 'index', intersect: false } }, scales: { y: { grid: { color: '#F0F0F0' } }, x: { grid: { display: false } } } }
    });

    const totalGuruSaatIni = data.guru[data.guru.length - 1];
    const arrayGuruSaatIni = [totalGuruSaatIni, totalGuruSaatIni, totalGuruSaatIni]; 

    chartDefisitInstance = new Chart(ctxDefisit, {
        type: 'bar',
        data: {
            labels: data.future_years,
            datasets: [
                { label: 'Guru Eksisting (Saat Ini)', data: arrayGuruSaatIni, backgroundColor: '#FFCC00', borderRadius: 5, barPercentage: 0.6 },
                { label: 'Target Kebutuhan Guru (1:30)', data: data.kebutuhan_guru, backgroundColor: '#34C759', borderRadius: 5, barPercentage: 0.6 }
            ]
        },
        options: { 
            responsive: true, 
            plugins: { 
                legend: { position: 'top' },
                tooltip: {
                    callbacks: {
                        afterLabel: function(context) {
                            const target = data.kebutuhan_guru[context.dataIndex];
                            const selisih = totalGuruSaatIni - target;
                            if (context.datasetIndex === 1) {
                                return selisih >= 0 ? `Status: Surplus/Aman (+${formatTitik(selisih)})` : `Status: Defisit/Kurang (${formatTitik(selisih)})`;
                            }
                        }
                    }
                } 
            }, 
            scales: { y: { beginAtZero: true, grid: { color: '#F0F0F0' } }, x: { grid: { display: false } } } 
        }
    });
}

// UPDATE LAYAR KESELURUHAN (Saat Filter Berubah)
function updateDashboard() {
    const jenjang = document.getElementById('selectJenjang').value;
    const idx = parseInt(document.getElementById('selectTahun').value); // Nilainya 0, 1, atau 2
    
    const data = semuaPrediksi[jenjang];
    const targetYear = data.future_years[idx];

    document.getElementById('txtSiswaTarget').innerText = formatTitik(data.future_students[idx]) + " Siswa";
    document.getElementById('txtGuruTarget').innerText = formatTitik(data.kebutuhan_guru[idx]);
    
    const defisitGuru = data.kekurangan_guru[idx];
    if (defisitGuru > 0) {
        document.getElementById('txtInsight').innerHTML = `Perkiraan kekurangan <strong class="text-warning">${formatTitik(defisitGuru)} guru</strong> pada tahun ${targetYear}.`;
    } else {
        document.getElementById('txtInsight').innerHTML = `Ketersediaan guru eksisting <strong>mencukupi</strong> proyeksi siswa pada tahun ${targetYear}.`;
    }

    const labelTahunLengkap = [...data.tahun, ...data.future_years];
    const siswaHistoris = [...data.siswa];
    data.future_years.forEach(() => siswaHistoris.push(null));
    const siswaPrediksi = Array(data.tahun.length - 1).fill(null);
    siswaPrediksi.push(data.siswa[data.siswa.length - 1]);
    siswaPrediksi.push(...data.future_students);
    const guruHistoris = [...data.guru];
    data.future_years.forEach(() => guruHistoris.push(null));

    chartForecastInstance.data.labels = labelTahunLengkap;
    chartForecastInstance.data.datasets[0].data = siswaHistoris;
    chartForecastInstance.data.datasets[1].data = siswaPrediksi;
    chartForecastInstance.data.datasets[2].data = guruHistoris;
    chartForecastInstance.update();

    const totalGuruSaatIni = data.guru[data.guru.length - 1];
    const arrayGuruSaatIni = [totalGuruSaatIni, totalGuruSaatIni, totalGuruSaatIni]; 
    
    chartDefisitInstance.data.labels = data.future_years;
    chartDefisitInstance.data.datasets[0].data = arrayGuruSaatIni;
    chartDefisitInstance.data.datasets[1].data = data.kebutuhan_guru;
    chartDefisitInstance.options.plugins.tooltip.callbacks.afterLabel = function(context) {
        const target = data.kebutuhan_guru[context.dataIndex];
        const selisih = totalGuruSaatIni - target;
        if (context.datasetIndex === 1) {
            return selisih >= 0 ? `Status: Surplus/Aman (+${formatTitik(selisih)})` : `Status: Defisit/Kurang (${formatTitik(selisih)})`;
        }
    };
    chartDefisitInstance.update();

    updateTabelProvinsi(jenjang, idx);
}

// UPDATE TABEL PROVINSI PURE DATA PROJECTION
function updateTabelProvinsi(jenjang, tahunIndex) {
    const tbody = document.getElementById('tableProvinsiBody');
    tbody.innerHTML = ''; 
    
    const dataAwal = semuaPrediksi[jenjang];
    if (!dataAwal || !dataAwal.rincian_provinsi_all) return;
    
    const dataProvinsi = dataAwal.rincian_provinsi_all[tahunIndex];
    
    dataProvinsi.forEach(prov => {
        let selisihHtml = prov.selisih > 0 ? 
            `<span class="text-danger fw-bold">+${formatTitik(prov.selisih)} (Defisit)</span>` : 
            `<span class="text-success fw-bold">${formatTitik(prov.selisih)} (Surplus)</span>`;

        const tr = document.createElement('tr');
        tr.innerHTML = `
            <td class="ps-4 fw-bold text-dark">${prov.provinsi}</td>
            <td>${formatTitik(prov.siswa_masa_depan)}</td>
            <td>${formatTitik(prov.kebutuhan_ideal)}</td>
            <td>${formatTitik(prov.guru_eksisting)}</td>
            <td>${selisihHtml}</td>
        `;
        tbody.appendChild(tr);
    });
}

window.onload = function() {
    initCharts(semuaPrediksi['Nasional']); 
    updateDashboard();
};

document.getElementById('selectJenjang').addEventListener('change', updateDashboard);
document.getElementById('selectTahun').addEventListener('change', updateDashboard);
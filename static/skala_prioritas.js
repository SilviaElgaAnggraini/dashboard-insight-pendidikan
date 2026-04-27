let tabelData = $('#tabelData').DataTable({ 
    pageLength: 10, lengthChange: false, language: { search: "Cari Provinsi:" } 
});

let scatterChart; 

const getColor = (status) => {
    if(status.includes("Kritis")) return '#FF3B30';
    if(status.includes("Infrastruktur")) return '#FF9500';
    if(status.includes("Guru")) return '#FFCC00';
    return '#34C759';
};

function formatRibuan(angka) { 
    return angka.toString().replace(/\B(?=(\d{3})+(?!\d))/g, "."); 
}

const kamusPeta = {
    "Aceh": "id-ac", "Sumatera Utara": "id-su", "Sumatera Barat": "id-sb",
    "Riau": "id-ri", "Jambi": "id-ja", "Sumatera Selatan": "id-sl",
    "Bengkulu": "id-be", "Lampung": "id-1024",
    "Kepulauan Bangka Belitung": "id-bb", "Kepulauan Riau": "id-kr", 
    "DKI Jakarta": "id-jk", "Jawa Barat": "id-jr", "Jawa Tengah": "id-jt", 
    "DI Yogyakarta": "id-yo", "Jawa Timur": "id-ji", "Banten": "id-bt", 
    "Bali": "id-ba", "Nusa Tenggara Barat": "id-nb", "Nusa Tenggara Timur": "id-nt", 
    "Kalimantan Barat": "id-kb", "Kalimantan Tengah": "id-kt", 
    "Kalimantan Selatan": "id-ks", "Kalimantan Timur": "id-ki", 
    "Kalimantan Utara": "id-ku", "Sulawesi Utara": "id-sw", 
    "Sulawesi Tengah": "id-st", "Sulawesi Selatan": "id-se", 
    "Sulawesi Tenggara": "id-sg", "Gorontalo": "id-go", "Sulawesi Barat": "id-sr", 
    "Maluku": "id-ma", "Maluku Utara": "id-la", 
    "Papua Barat": "id-pb", "Papua": "id-pa"
};

function updateDashboard() {
    const jenjang = document.getElementById('selectJenjang').value;
    
    const dataPilihan = dataLengkap[jenjang] || [];

    // Update Card KPI
    if (rekapJenjang[jenjang]) {
        document.getElementById('txtTotalSiswa').innerText = formatRibuan(rekapJenjang[jenjang].siswa);
        document.getElementById('txtTotalGuru').innerText = formatRibuan(rekapJenjang[jenjang].guru);
    }

    // Data Baru untuk Chart
    const scatterPoints = dataPilihan.map(item => ({
        x: item.Rasio_Siswa_Guru, y: item.Persen_Rusak, 
        provinsi: item.Provinsi, status: item.Status,
        backgroundColor: getColor(item.Status)
    }));

    // Scatter Chart
    if(scatterChart) scatterChart.destroy();
    scatterChart = new Chart(document.getElementById('scatterKuadran'), {
        type: 'scatter',
        data: {
            datasets: [{
                label: 'Provinsi', data: scatterPoints,
                pointBackgroundColor: scatterPoints.map(p => p.backgroundColor),
                pointBorderColor: '#FFF', pointBorderWidth: 1, pointRadius: 7, pointHoverRadius: 10
            }]
        },
        options: {
            responsive: true,
            plugins: {
                legend: { display: false },
                tooltip: {
                    callbacks: {
                        label: function(ctx) {
                            const pt = ctx.raw;
                            return `${pt.provinsi} - ${pt.status} (Guru: ${pt.x}, Rusak: ${pt.y}%)`;
                        }
                    }
                },
                annotation: {
                    annotations: {
                        line1: { type: 'line', xMin: 30, xMax: 30, borderColor: 'rgba(255,59,48,0.5)', borderWidth: 2, borderDash: [5,5], label: { display: true, content: 'Batas Rasio (30)', position: 'end' } },
                        line2: { type: 'line', yMin: 10, yMax: 10, borderColor: 'rgba(255,59,48,0.5)', borderWidth: 2, borderDash: [5,5], label: { display: true, content: 'Batas Rusak (10%)', position: 'start' } }
                    }
                }
            },
            scales: {
                x: { title: { display: true, text: 'Rasio (Siswa/Guru)', font: {weight: 'bold'} }, min: 0 },
                y: { title: { display: true, text: 'Kelas Rusak (%)', font: {weight: 'bold'} }, min: 0 }
            }
        }
    });

    // PETA INDONESIA
    const dataPetaOlah = dataPilihan.map(item => {
        let nilaiWarna = 1; 
        if (item.Status.includes("Kritis")) { nilaiWarna = 4; }
        else if (item.Status.includes("Guru")) { nilaiWarna = 3; }
        else if (item.Status.includes("Infrastruktur")) { nilaiWarna = 2; }

        return {
            'hc-key': kamusPeta[item.Provinsi.trim()],
            'value': nilaiWarna,                
            'provinsi': item.Provinsi,          
            'status': item.Status,
            'rasio': item.Rasio_Siswa_Guru,
            'rusak': item.Persen_Rusak
        };
    });

    Highcharts.mapChart('petaIndonesia', {
        chart: { map: 'countries/id/id-all', backgroundColor: 'transparent' },
        title: { text: '' }, 
        mapNavigation: { enabled: true, buttonOptions: { verticalAlign: 'bottom' } },
        colorAxis: {
            dataClasses: [
                { to: 1.5, color: '#28a745', name: 'Aman / Sesuai Standar' },
                { from: 1.5, to: 2.5, color: '#FF9500', name: 'Mendesak Infrastruktur' },
                { from: 2.5, to: 3.5, color: '#FFCC00', name: 'Mendesak Guru' },   
                { from: 3.5, color: '#dc3545', name: 'Kritis' }               
            ]
        },
        tooltip: {
            useHTML: true,
            formatter: function() {
                if (!this.point.provinsi) return 'Data Tidak Tersedia';
                return `
                    <div style="font-family: Poppins, sans-serif; padding: 5px;">
                        <b style="font-size: 14px;">${this.point.provinsi}</b><br/>
                        <hr style="margin: 5px 0;">
                        Kondisi: <b>${this.point.status}</b><br/>
                        Rasio Guru: <b>${this.point.rasio}</b><br/>
                        Kelas Rusak: <b>${this.point.rusak}%</b>
                    </div>
                `;
            }
        },
        series: [{
            data: dataPetaOlah,
            name: 'Kondisi Kedaruratan',
            joinBy: 'hc-key',
            states: { hover: { color: '#a4edba' } }, 
            dataLabels: { enabled: false }
        }],
        credits: { enabled: false }
    });

    // 5. Tabel 
    tabelData.clear();
    dataPilihan.forEach(row => {
        let badgeHtml = "";
        if(row.Status.includes("Kritis")) badgeHtml = `<span class="badge bg-danger rounded-pill px-3 py-2">${row.Status}</span>`;
        else if(row.Status.includes("Infrastruktur")) badgeHtml = `<span class="badge" style="background-color: #ffc107; color: #333; border-radius: 50px; padding: 8px 16px;">${row.Status}</span>`;
        else if(row.Status.includes("Guru")) badgeHtml = `<span class="badge" style="background-color: #FFCC00; color: #333; border-radius: 50px; padding: 8px 16px;">${row.Status}</span>`;
        else badgeHtml = `<span class="badge bg-success rounded-pill px-3 py-2">${row.Status}</span>`;

        let textRasio = row.Rasio_Siswa_Guru > 30 ? `<span class="text-danger fw-bold">${row.Rasio_Siswa_Guru}</span>` : row.Rasio_Siswa_Guru;
        let textRusak = row.Persen_Rusak > 10 ? `<span class="text-danger fw-bold">${row.Persen_Rusak}%</span>` : `${row.Persen_Rusak}%`;

        tabelData.row.add([
            `<span class="fw-bold">${row.Provinsi}</span>`,
            textRasio,
            textRusak,
            badgeHtml
        ]);
    });
    tabelData.draw();
}

window.onload = function() {
    updateDashboard();
};

document.getElementById('selectJenjang').addEventListener('change', updateDashboard);
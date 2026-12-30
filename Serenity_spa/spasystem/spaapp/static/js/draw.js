function drawChart(canvasId, labels, data, labelTitle, chartType = 'bar') {
    const ctx = document.getElementById(canvasId);
    if (!ctx) return;

    const colors = [
        'rgba(255, 99, 132, 0.7)',
        'rgba(54, 162, 235, 0.7)',
        'rgba(255, 206, 86, 0.7)',
        'rgba(75, 192, 192, 0.7)',
        'rgba(153, 102, 255, 0.7)',
        'rgba(255, 159, 64, 0.7)'
    ];

    new Chart(ctx, {
        type: chartType,
        data: {
            labels: labels,
            datasets: [{
                label: labelTitle,
                data: data,
                borderWidth: 1,
                backgroundColor: labels.map((_, idx) => colors[idx % colors.length])
            }]
        },
        options: {
            scales: (chartType === 'bar' || chartType === 'line') ? {
                y: { beginAtZero: true }
            } : {}
        }
    });
}
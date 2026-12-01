// assets/exportar_simulador.js

function cargarScript(url, callback) {
    var script = document.createElement('script');
    script.src = url;
    script.onload = callback;
    document.head.appendChild(script);
}

window.exportarSimuladorPDF = function(n_clicks) {
    if (!n_clicks) return null;
    
    cargarScript('https://cdnjs.cloudflare.com/ajax/libs/html2canvas/1.4.1/html2canvas.min.js', function() {
        cargarScript('https://cdnjs.cloudflare.com/ajax/libs/jspdf/2.5.1/jspdf.umd.min.js', function() {
            var elemento = document.getElementById('contenedor-planificador');
            html2canvas(elemento, {scale: 2, useCORS: true}).then(function(canvas) {
                var { jsPDF } = window.jspdf;
                var pdf = new jsPDF('p', 'mm', 'a4');
                var imgData = canvas.toDataURL('image/png');
                var imgWidth = 210;
                var imgHeight = canvas.height * imgWidth / canvas.width;
                if (imgHeight > 297) {
                    var paginas = Math.ceil(imgHeight / 297);
                    for (var i = 0; i < paginas; i++) {
                        if (i > 0) pdf.addPage();
                        pdf.addImage(imgData, 'PNG', 0, -(i * 297), imgWidth, imgHeight);
                    }
                } else {
                    pdf.addImage(imgData, 'PNG', 0, 0, imgWidth, imgHeight);
                }
                pdf.save('simulador_escenario.pdf');
            });
        });
    });
    return null;
}
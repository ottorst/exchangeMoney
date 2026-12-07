// Configura un campo de texto que filtra las opciones de un select.
function configurarBuscador(inputId, selectId) {
	// Obtiene el campo de búsqueda.
	const input = document.getElementById(inputId);
	// Obtiene la lista desplegable asociada.
	const select = document.getElementById(selectId);
	// Termina si alguno de los elementos no existe.
	if (!input || !select) return;

	// Conserva una copia de todas las opciones originales.
	const opcionesOriginales = Array.from(select.options);

	// Reacciona cada vez que el usuario modifica el texto.
	input.addEventListener("input", function () {
		// Convierte el filtro a minúsculas y elimina espacios extremos.
		const filtro = this.value.toLowerCase().trim();
		// Conserva temporalmente la opción seleccionada.
		const valorActual = select.value;
		// Vacía temporalmente la lista.
		select.innerHTML = "";

		// Conserva solo las opciones cuyo texto contiene el filtro.
		const coincidencias = opcionesOriginales.filter((opt) =>
			opt.text.toLowerCase().includes(filtro),
		);

		// Añade al select cada opción que pasó el filtro.
		coincidencias.forEach((opt) => select.appendChild(opt));

		// Restablece la selección anterior si todavía aparece.
		if (coincidencias.some((opt) => opt.value === valorActual)) {
			select.value = valorActual;
		}
	});
}

// Activa el buscador para la divisa origen.
configurarBuscador("buscarOrigen", "origen");
// Activa el buscador para la divisa destino.
configurarBuscador("buscarDestino", "destino");

// Obtiene el botón que intercambia las divisas.
const btnIntercambiar = document.getElementById("btnIntercambiar");
// Solo configura el evento si el botón existe.
if (btnIntercambiar) {
	// Ejecuta el intercambio al hacer clic.
	btnIntercambiar.addEventListener("click", function () {
		// Obtiene el select de origen.
		const selectOrigen = document.getElementById("origen");
		// Obtiene el select de destino.
		const selectDestino = document.getElementById("destino");
		// Guarda temporalmente el valor origen.
		const temp = selectOrigen.value;
		// Asigna el destino como nuevo origen.
		selectOrigen.value = selectDestino.value;
		// Asigna el origen temporal como nuevo destino.
		selectDestino.value = temp;
	});
}

// Obtiene el canvas creado por el resultado.
const canvas = document.getElementById("graficoHistorico");
// Solo crea el gráfico cuando existe un canvas.
if (canvas) {
	// Obtiene el contexto 2D necesario para Chart.js.
	const ctx = canvas.getContext("2d");
	// Convierte las fechas almacenadas desde Jinja en un arreglo JS.
	const fechas = JSON.parse(canvas.dataset.fechas);
	// Convierte las tasas almacenadas desde Jinja en un arreglo JS.
	const valores = JSON.parse(canvas.dataset.valores);
	// Lee si la variación final fue positiva.
	const esSubida = canvas.dataset.subida === "true";
	// Obtiene la descripción que aparecerá como conjunto de datos.
	const etiqueta = canvas.dataset.etiqueta;

	// Selecciona verde para subida y rojo para bajada.
	const colorLinea = esSubida ? "#16a34a" : "#dc2626";
	// Selecciona un relleno semitransparente del mismo color.
	const colorFondo = esSubida ? "rgba(22, 163, 74, 0.1)" : "rgba(220, 38, 38, 0.1)";

	// Crea una nueva instancia de gráfico lineal.
	new Chart(ctx, {
		// Indica que el gráfico debe usar líneas.
		type: "line",
		data: {
			// Usa las fechas como etiquetas del eje horizontal.
			labels: fechas,
			datasets: [
				{
					// Define el texto técnico de la serie.
					label: etiqueta,
					// Define los valores numéricos trazados.
					data: valores,
					// Aplica el color calculado al contorno.
					borderColor: colorLinea,
					// Aplica el relleno semitransparente.
					backgroundColor: colorFondo,
					// Define el grosor de la línea.
					borderWidth: 2,
					// Rellena el área bajo la línea.
					fill: true,
					// Suaviza las conexiones entre puntos.
					tension: 0.3,
					// Reduce el tamaño visible de los puntos.
					pointRadius: 2,
				},
			],
		},
		options: {
			// Permite que el gráfico se ajuste al contenedor.
			responsive: true,
			// Desactiva la relación automática de altura y ancho.
			maintainAspectRatio: false,
			// Oculta la leyenda porque el subtítulo ya identifica la serie.
			plugins: { legend: { display: false } },
			scales: {
				// Oculta las líneas verticales del eje X.
				x: {
					grid: { display: false },
					ticks: { color: "#9ca3af" },
				},
				// Muestra hasta cuatro decimales en el eje Y.
				y: {
					grid: { color: "rgba(148, 163, 184, 0.12)" },
					ticks: { color: "#9ca3af", precision: 4 },
				},
			},
		},
	});
}

# Importa funciones para trabajar con fechas y periodos de tiempo.
from datetime import datetime, timedelta
# Importa Flask y las herramientas necesarias para rutas y plantillas.
from flask import Flask, render_template, request
# Importa Requests para consultar la API REST de tipos de cambio.
import requests

# Crea la aplicación Flask con este módulo como ubicación base.
app = Flask(__name__)

# Define la URL base de la API Frankfurter versión 2.
API_BASE = "https://api.frankfurter.dev/v2"
# Define las divisas que aparecerán en la comparativa rápida.
DIVISAS_REFERENCIA = ["EUR", "USD", "GBP", "JPY", "MXN", "CHF", "COP", "ARS", "VES"]

# Inicializa la caché en memoria del catálogo de divisas.
_cache_divisas = {}


# Descarga y normaliza el catálogo de divisas disponible en la API.
def obtener_divisas():
    # Permite modificar la caché definida fuera de la función.
    global _cache_divisas
    # Evita una petición nueva si el catálogo ya fue descargado.
    if _cache_divisas:
        return _cache_divisas

    try:
        # Solicita el catálogo al endpoint de divisas con 10 segundos de espera.
        resp = requests.get(f"{API_BASE}/currencies", timeout=10)
        # Lanza una excepción si la API devuelve un estado HTTP de error.
        resp.raise_for_status()
        # Convierte la respuesta JSON recibida en una estructura de Python.
        datos = resp.json()

        # Adapta la respuesta cuando la API entrega una lista de elementos.
        if isinstance(datos, list):
            # Crea un diccionario vacío que almacenará cada divisa.
            catalogo = {}
            # Recorre una a una las divisas recibidas.
            for item in datos:
                # Obtiene el código usando los nombres alternativos admitidos.
                codigo = item.get("iso_code") or item.get("code")
                # Solo incorpora códigos válidos y no vacíos.
                if codigo:
                    catalogo[codigo] = {
                        # Usa el nombre recibido o el código como valor alternativo.
                        "name": item.get("name", codigo),
                        # Usa el símbolo recibido o una cadena vacía.
                        "symbol": item.get("symbol", ""),
                    }
        else:
            # Adapta respuestas JSON en forma de diccionario.
            catalogo = {
                # Conserva cada código como clave del catálogo.
                codigo: {
                    # Obtiene el nombre sin asumir que cada valor sea un diccionario.
                    "name": info.get("name", codigo) if isinstance(info, dict) else str(info),
                    # Obtiene el símbolo solo cuando el valor contiene un diccionario.
                    "symbol": info.get("symbol", "") if isinstance(info, dict) else "",
                }
                # Recorre todos los pares código-información recibidos.
                for codigo, info in datos.items()
            }

        # Guarda una copia ordenada alfabéticamente en la caché.
        _cache_divisas = dict(sorted(catalogo.items()))
        # Devuelve el catálogo obtenido desde la API.
        return _cache_divisas
    except Exception:
        # Devuelve un catálogo mínimo si la API no está disponible.
        return {
            "EUR": {"name": "Euro", "symbol": "€"},
            "USD": {"name": "US Dollar", "symbol": "$"},
            "GBP": {"name": "British Pound", "symbol": "£"},
            "JPY": {"name": "Japanese Yen", "symbol": "¥"},
            "MXN": {"name": "Mexican Peso", "symbol": "$"},
            "CHF": {"name": "Swiss Franc", "symbol": "CHF"},
            "COP": {"name": "Colombian Peso", "symbol": "$"},
            "ARS": {"name": "Argentine Peso", "symbol": "$"},
            "VES": {"name": "Venezuelan Bolívar Soberano", "symbol": "Bs"},
        }


# Normaliza distintas formas de respuesta de tasas en un diccionario común.
def extraer_tasas_v2(datos_json, origen):
    # Crea el contenedor de tasas por código de divisa.
    tasas = {}
    # Usa la fecha actual hasta que la API proporcione una fecha concreta.
    fecha = datetime.now().strftime("%Y-%m-%d")

    # Procesa respuestas expresadas como una lista de filas.
    if isinstance(datos_json, list):
        # Recorre cada fila recibida.
        for fila in datos_json:
            # Obtiene el código destino con nombres de campo alternativos.
            quote = fila.get("quote") or fila.get("currency")
            # Obtiene el valor numérico de la tasa.
            rate = fila.get("rate")
            # Solo añade una tasa si tiene código y valor.
            if quote and rate is not None:
                tasas[quote] = float(rate)
            # Conserva la fecha si la fila incluye una.
            if fila.get("date"):
                fecha = fila["date"]
    # Procesa respuestas expresadas como diccionario.
    elif isinstance(datos_json, dict):
        # Lee el formato que contiene una clave "rates".
        if "rates" in datos_json:
            # Convierte todos los valores recibidos a números flotantes.
            tasas = {k: float(v) for k, v in datos_json["rates"].items()}
            # Usa la fecha de la respuesta o mantiene la fecha actual.
            fecha = datos_json.get("date", fecha)
        else:
            # Interpreta claves directas cuyo valor sea numérico.
            tasas = {
                k: float(v)
                for k, v in datos_json.items()
                if isinstance(v, (int, float))
            }

    # Añade la moneda base con una tasa de 1.0 respecto a sí misma.
    tasas[origen] = 1.0
    # Devuelve el conjunto de tasas normalizado y la fecha asociada.
    return tasas, fecha


# Obtiene los datos diarios de los últimos 30 días para dibujar el gráfico.
def obtener_historico_30d(origen, destino):
    # Evita consultar la API cuando ambas monedas son iguales.
    if origen == destino:
        # Construye una fecha actual y una tasa constante.
        hoy = datetime.now().strftime("%Y-%m-%d")
        return [hoy], [1.0], 0.0

    # Calcula hoy y la fecha 30 días atrás.
    fin = datetime.now().date()
    inicio = fin - timedelta(days=30)

    try:
        # Selecciona el endpoint de tipos históricos.
        url = f"{API_BASE}/rates"
        # Define base, destino y periodo de consulta.
        params = {
            "base": origen,
            "quotes": destino,
            "from": inicio.isoformat(),
            "to": fin.isoformat(),
        }
        # Realiza la petición HTTP con un tiempo máximo de 10 segundos.
        resp = requests.get(url, params=params, timeout=10)
        # Comprueba que el estado HTTP indique éxito.
        resp.raise_for_status()
        # Convierte la respuesta JSON en datos de Python.
        datos = resp.json()

        # Crea un diccionario que relaciona cada fecha con su tasa.
        puntos = {}
        # Procesa respuestas históricas con formato de lista.
        if isinstance(datos, list):
            # Recorre las filas históricas.
            for fila in datos:
                # Lee la fecha y el valor de cada fila.
                fecha = fila.get("date")
                rate = fila.get("rate")
                # Añade puntos que contengan fecha y tasa.
                if fecha and rate is not None:
                    puntos[fecha] = float(rate)
        # Procesa respuestas históricas con una clave "rates".
        elif isinstance(datos, dict) and "rates" in datos:
            # Recorre fecha por fecha.
            for fecha, valores in datos["rates"].items():
                # Extrae la tasa destino solo si está presente.
                if isinstance(valores, dict) and destino in valores:
                    puntos[fecha] = float(valores[destino])

        # Ordena las fechas cronológicamente.
        fechas_ordenadas = sorted(puntos.keys())
        # Genera la lista de tasas siguiendo ese mismo orden.
        valores_ordenados = [puntos[f] for f in fechas_ordenadas]

        # Calcula el cambio porcentual solo si hay datos suficientes.
        if len(valores_ordenados) >= 2 and valores_ordenados[0] != 0:
            diff = ((valores_ordenados[-1] - valores_ordenados[0]) / valores_ordenados[0]) * 100
        else:
            # Indica que no existe variación calculable.
            diff = None

        # Devuelve fechas, tasas y cambio porcentual.
        return fechas_ordenadas, valores_ordenados, diff
    except Exception:
        # Devuelve datos vacíos si ocurre cualquier fallo de obtención.
        return [], [], None


# Registra la ruta principal y admite navegación y envíos del formulario.
@app.route("/", methods=["GET", "POST"])
def index():
    # Obtiene el catálogo, usando caché o valores de respaldo.
    divisas = obtener_divisas()
    # Establece el importe inicial mostrado por defecto.
    cantidad = 100.0
    # Establece la moneda origen predeterminada.
    origen = "EUR"
    # Establece la moneda destino predeterminada.
    destino = "USD"
    # Inicializa el resultado porque no existe antes del POST.
    resultado = None
    # Inicializa el mensaje de error vacío.
    error = None

    # Ejecuta el procesamiento solo cuando el usuario envía el formulario.
    if request.method == "POST":
        try:
            # Convierte el importe enviado desde HTML a número flotante.
            cantidad = float(request.form.get("cantidad", 100))
            # Rechaza importes iguales o inferiores a cero.
            if cantidad <= 0:
                raise ValueError("El importe debe ser mayor que cero.")

            # Lee y normaliza las monedas origen y destino a mayúsculas.
            origen = request.form.get("origen", "EUR").upper()
            destino = request.form.get("destino", "USD").upper()

            # Trata directamente el caso en que ambas monedas coinciden.
            if origen == destino:
                # Asigna una tasa unitaria.
                tasa = 1.0
                # Usa la fecha actual.
                fecha = datetime.now().strftime("%Y-%m-%d")
                # Construye tasas unitarias para la comparativa.
                tasas_todas = {c: 1.0 for c in DIVISAS_REFERENCIA}
            else:
                # Construye destinos únicos sin repetir la moneda origen.
                objetivos = list(set([destino] + DIVISAS_REFERENCIA) - {origen})
                # Solicita todas las tasas necesarias en una única petición.
                resp = requests.get(
                    f"{API_BASE}/rates",
                    params={"base": origen, "quotes": ",".join(objetivos)},
                    timeout=10,
                )
                # Comprueba el estado HTTP de la respuesta.
                resp.raise_for_status()
                # Normaliza las tasas y obtiene la fecha desde el JSON.
                tasas_todas, fecha = extraer_tasas_v2(resp.json(), origen)

                # Detiene el proceso si no existe tasa para la divisa destino.
                if destino not in tasas_todas:
                    raise ValueError(f"No hay tipo de cambio disponible de {origen} a {destino}.")
                # Selecciona la tasa usada para la conversión principal.
                tasa = tasas_todas[destino]

            # Obtiene serie, valores y variación de los últimos 30 días.
            fechas_grafico, valores_grafico, diferencia_30d = obtener_historico_30d(origen, destino)

            # Construye las filas de la comparativa rápida.
            comparativa = []
            # Recorre todas las divisas de referencia.
            for cod in DIVISAS_REFERENCIA:
                # Excluye la moneda origen y las divisas sin tasa conocida.
                if cod != origen and cod in tasas_todas:
                    comparativa.append(
                        {
                            # Guarda el código ISO mostrado en la tabla.
                            "codigo": cod,
                            # Obtiene el nombre desde el catálogo o usa el código.
                            "nombre": divisas.get(cod, {}).get("name", cod),
                            # Conserva la tasa usada para esta divisa.
                            "tasa": tasas_todas[cod],
                            # Calcula el equivalente del importe solicitado.
                            "valor": cantidad * tasas_todas[cod],
                        }
                    )

            # Agrupa todos los datos que la plantilla HTML necesita.
            resultado = {
                "convertido": cantidad * tasa,
                "tasa": tasa,
                "fecha": fecha,
                "diferencia_30d": diferencia_30d,
                "fechas_grafico": fechas_grafico,
                "valores_grafico": valores_grafico,
                "comparativa": comparativa,
            }

        # Convierte errores de validación o importe inválido en un mensaje visible.
        except ValueError as ve:
            error = str(ve)
        # Convierte fallos de red o HTTP en un mensaje específico.
        except requests.RequestException:
            error = "No se pudo conectar con la API de Frankfurter. Inténtalo de nuevo en unos segundos."
        # Convierte otros fallos inesperados en un mensaje visible.
        except Exception as e:
            error = f"Ocurrió un error inesperado: {e}"

    # Renderiza la plantilla y entrega todos los datos calculados.
    return render_template(
        "index.html",
        divisas=divisas,
        cantidad=cantidad,
        origen=origen,
        destino=destino,
        resultado=resultado,
        error=error,
    )


# Ejecuta el servidor de desarrollo solo al iniciar este archivo directamente.
if __name__ == "__main__":
    app.run(debug=True)

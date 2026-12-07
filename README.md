# English

# 💱 Flask Currency Converter

Web application for teaching my son and nephew how to check exchange rates, convert amounts, and compare results across major currencies. The data comes from **Frankfurter Exchange Rate API v2** and does not require an API key.

## Features

- Dynamic currency catalog with ISO code, name, and symbol.
- Amount conversion between currencies.
- Built-in search to filter source and destination lists.
- Quick currency swapping.
- 30-day history chart rendered with Chart.js.
- Comparison against EUR, USD, GBP, JPY, MXN, CHF, COP, ARS, and VES.
- `VEF` is not available in the v2 catalog; the current Venezuelan bolívar code is `VES`.
- In-memory catalog cache and visible error handling.

## Technologies

- Python 3
- Flask and Jinja2
- Requests
- HTML5 and CSS3
- JavaScript
- Bootstrap 5
- Chart.js

## Requirements

- Python 3.10 or newer recommended.
- HTTPS access to `https://api.frankfurter.dev`.
- A Python virtual environment.

## Installation

Run these commands from the project folder:

```bash
# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows
python -m venv .venv
.venv\Scripts\activate
```

Install the pinned dependencies:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Running the Application

```bash
python app.py
```

Open `http://127.0.0.1:5000` in your browser.

> Development mode enables `debug=True`. Do not use this option in production.

## Usage

1. Enter an amount greater than zero.
2. Select the source currency.
3. Select the destination currency.
4. Click **Convert**.
5. Review the result, 30-day percentage change, and comparison.

Use the `⇄` button to swap the source and destination currencies, or type in the search fields to filter the lists.

## Project Structure

```text
exchangeMoney/
├── app.py                 # Flask server and request logic
├── requirements.txt       # Direct dependencies
├── README.md              # Project documentation
├── .gitignore             # Git exclusions
├── path/to/venv/          # Existing virtual environment
├── static/
│   └── css/
│       └── style.css      # Dark theme and custom styles
└── templates/
    └── index.html         # Template and JavaScript
```

## Existing Virtual Environment

This project currently includes a virtual environment in `path/to/venv/`. To use it on macOS/Linux:

```bash
source path/to/venv/bin/activate
python -m pip check
```

For a clean new installation, `.venv/` is recommended instead of `path/to/venv/` because it uses a standard, simplified path.

## Dependencies

The direct dependencies are pinned in `requirements.txt`. Check their status with:

```bash
python -m pip check
python -m pip freeze
```

## API

The application primarily uses:

- `GET /v2/currencies`: currency catalog.
- `GET /v2/rates`: current and comparative rates.
- `GET /v2/rates?base=...&quotes=...&from=...&to=...`: 30-day history.

---

# Español

# 💱 Conversor de divisas con Flask

Aplicación web para explicar a mi hijo y a mi sobrino sobre cómo consultar tipos de cambio, convertir importes y comparar resultados con las principales divisas. Los datos proceden de **Frankfurter Exchange Rate API v2** y no requieren API key.

## Funcionalidades

- Catálogo dinámico de divisas con código ISO, nombre y símbolo.
- Conversión de importes entre divisas.
- Buscador integrado para filtrar las listas de origen y destino.
- Intercambio rápido de las divisas seleccionadas.
- Histórico de los últimos 30 días representado con Chart.js.
- Comparativa frente a EUR, USD, GBP, JPY, MXN, CHF, COP, ARS y VES.
- `VEF` no está disponible en el catálogo v2; el código vigente para el bolívar venezolano es `VES`.
- Caché en memoria del catálogo y gestión visible de errores.

## Tecnologías

- Python 3
- Flask y Jinja2
- Requests
- HTML5 y CSS3
- JavaScript
- Bootstrap 5
- Chart.js

## Requisitos

- Python 3.10 o posterior recomendado.
- Acceso HTTPS a `https://api.frankfurter.dev`.
- Entorno virtual de Python.

## Instalación

Desde la carpeta del proyecto:

```bash
# macOS/Linux
python3 -m venv .venv
source .venv/bin/activate

# Windows
python -m venv .venv
.venv\Scripts\activate
```

Instala las dependencias fijadas:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

## Ejecución

```bash
python app.py
```

Abre `http://127.0.0.1:5000` en el navegador.

> El modo de desarrollo activa `debug=True`. No uses esa opción en producción.

## Uso

1. Introduce un importe mayor que cero.
2. Selecciona la divisa de origen.
3. Selecciona la divisa de destino.
4. Pulsa **Convertir**.
5. Consulta el resultado, el porcentaje de 30 días y la comparativa.

Puedes usar el botón `⇄` para invertir origen y destino, o escribir en los buscadores para filtrar las listas.

## Estructura

```text
exchangeMoney/
├── app.py                 # Servidor Flask y lógica de consulta
├── requirements.txt       # Dependencias directas
├── README.md              # Documentación del proyecto
├── .gitignore             # Archivos excluidos de Git
├── path/to/venv/          # Entorno virtual existente en este proyecto
├── static/
│   └── css/
│       └── style.css      # Tema oscuro y estilos personalizados
└── templates/
    └── index.html         # Plantilla y JavaScript
```

## Entorno virtual existente

Este proyecto incluye actualmente un entorno virtual en `path/to/venv/`. Para usarlo en macOS/Linux:

```bash
source path/to/venv/bin/activate
python -m pip check
```

Para una instalación nueva y limpia se recomienda usar `.venv/` en lugar de `path/to/venv/`, porque mantiene una ruta estándar y simplificada.

## Dependencias

Las dependencias directas están fijadas en `requirements.txt`. Consulta su estado con:

```bash
python -m pip check
python -m pip freeze
```

## API

La aplicación usa principalmente:

- `GET /v2/currencies`: catálogo de divisas.
- `GET /v2/rates`: tasas actuales y comparativas.
- `GET /v2/rates?base=...&quotes=...&from=...&to=...`: histórico de 30 días.

(c) Otto Schmilinsky

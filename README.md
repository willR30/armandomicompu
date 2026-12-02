# armandomicompu

**English** | [Español](#español)

---

## English
<img width="1866" height="678" alt="image" src="https://github.com/user-attachments/assets/21d68dbb-3561-427c-9657-ee8ab8907d2a" />


### Description

**armandomicompu** is a small Flask web app that helps people choose a computer tailored to what they do. Users go through a short step-by-step wizard (activity, level, specs, brands, priorities, form factor, budget and contact details). At the end, the app builds a formatted request and opens WhatsApp (the mobile app or WhatsApp Web) with the message ready to send to the business, which then replies with a formal quote.

### Mission

Buying a computer is confusing: there are too many models, brands and technical terms. Our mission is to make that decision simple by translating what a person actually does (design, programming, video, accounting, gaming…) into clear specifications, and to connect them directly with someone who can offer a personalized quote through a channel they already use every day: WhatsApp.

### Features

- 8-step guided wizard with recommended specs based on activity and level.
- Pre-filled WhatsApp message with the customer's profile, specs, preferences and budget.
- Opens WhatsApp automatically (app or WhatsApp Web) with a fallback button.
- Requests are saved to a local `solicitudes.csv` file.
- Server-side validation, honeypot anti-spam field and per-IP rate limiting.

### Tech stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3.10+, Flask |
| Frontend | HTML5, CSS3, vanilla JavaScript |
| Messaging | WhatsApp click-to-chat links (`https://wa.me/`) |
| Storage | Local CSV file |

### Project structure

```
armandomicompu/
├── app.py              # Flask app and routes
├── solicitud.py        # Validation, WhatsApp message, CSV storage, rate limit
├── requirements.txt
├── templates/
│   └── index.html
└── static/
    ├── css/styles.css
    └── js/             # Frontend code
```

### Run locally

1. **Clone the project and enter the folder**

   ```bash
   git clone <your-repository-url>
   cd armandomicompu
   ```

2. **Create and activate a virtual environment**

   ```bash
   # Linux / macOS
   python3 -m venv venv
   source venv/bin/activate

   # Windows (PowerShell)
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Set the WhatsApp number** (international format, digits only, no `+` or spaces; e.g. Nicaragua `505XXXXXXXX`)

   ```bash
   # Linux / macOS
   export WHATSAPP_NUMERO=505XXXXXXXX

   # Windows (PowerShell)
   $env:WHATSAPP_NUMERO="505XXXXXXXX"
   ```

   If the variable is empty, the request is still saved but WhatsApp will not open.

5. **Start the server**

   ```bash
   python app.py
   ```

6. **Open** <http://127.0.0.1:5000> in your browser.

> For auto-reload during development, set `FLASK_DEBUG=1` before running. Never enable debug mode in production.

### Roadmap

- **v1.0** (current): wizard + WhatsApp quote request.
- **v2.0**: compare real products from online stores (web scraping) and show matching proposals.

### Privacy note

Requests contain personal data (name, email, phone). `solicitudes.csv` is stored in plain text on the server: keep it out of version control and out of public folders.

---

## Español

### Descripción

**armandomicompu** es una pequeña aplicación web en Flask que ayuda a elegir una computadora a la medida de lo que hace cada persona. El usuario completa un asistente paso a paso (actividad, nivel, especificaciones, marcas, prioridades, formato, presupuesto y datos de contacto). Al final, la app arma una solicitud con formato y abre WhatsApp (la aplicación móvil o WhatsApp Web) con el mensaje listo para enviar al negocio, que responde con una cotización formal.

### Misión

Comprar una computadora es confuso: hay demasiados modelos, marcas y términos técnicos. Nuestra misión es simplificar esa decisión traduciendo lo que la persona realmente hace (diseño, programación, video, contabilidad, gaming…) en especificaciones claras, y conectarla directamente con alguien que pueda ofrecerle una cotización personalizada por un canal que ya usa a diario: WhatsApp.

### Características

- Asistente guiado de 8 pasos con especificaciones recomendadas según actividad y nivel.
- Mensaje de WhatsApp prellenado con perfil, especificaciones, preferencias y presupuesto del cliente.
- Abre WhatsApp automáticamente (app o WhatsApp Web) con un botón de respaldo.
- Las solicitudes se guardan en un archivo local `solicitudes.csv`.
- Validación en el servidor, campo trampa anti-spam y límite de solicitudes por IP.

### Tecnologías

| Capa | Tecnología |
|------|------------|
| Backend | Python 3.10+, Flask |
| Frontend | HTML5, CSS3, JavaScript puro |
| Mensajería | Enlaces de chat directo de WhatsApp (`https://wa.me/`) |
| Almacenamiento | Archivo CSV local |

### Estructura del proyecto

```
armandomicompu/
├── app.py              # Aplicación Flask y rutas
├── solicitud.py        # Validación, mensaje de WhatsApp, CSV y límite de uso
├── requirements.txt
├── templates/
│   └── index.html
└── static/
    ├── css/styles.css
    └── js/             # Código del frontend
```

### Ejecutar en local

1. **Clona el proyecto y entra a la carpeta**

   ```bash
   git clone <url-de-tu-repositorio>
   cd armandomicompu
   ```

2. **Crea y activa un entorno virtual**

   ```bash
   # Linux / macOS
   python3 -m venv venv
   source venv/bin/activate

   # Windows (PowerShell)
   python -m venv venv
   venv\Scripts\Activate.ps1
   ```

3. **Instala las dependencias**

   ```bash
   pip install -r requirements.txt
   ```

4. **Define el número de WhatsApp** (formato internacional, solo dígitos, sin `+` ni espacios; por ejemplo Nicaragua `505XXXXXXXX`)

   ```bash
   # Linux / macOS
   export WHATSAPP_NUMERO=505XXXXXXXX

   # Windows (PowerShell)
   $env:WHATSAPP_NUMERO="505XXXXXXXX"
   ```

   Si la variable está vacía, la solicitud se guarda igualmente pero WhatsApp no se abre.

5. **Inicia el servidor**

   ```bash
   python app.py
   ```

6. **Abre** <http://127.0.0.1:5000> en tu navegador.

> Para recarga automática en desarrollo, define `FLASK_DEBUG=1` antes de ejecutar. Nunca actives el modo debug en producción.

### Hoja de ruta

- **v1.0** (actual): asistente + solicitud de cotización por WhatsApp.
- **v2.0**: comparar productos reales de tiendas en línea (web scraping) y mostrar propuestas acordes.

### Nota de privacidad

Las solicitudes contienen datos personales (nombre, correo, teléfono). `solicitudes.csv` se guarda en texto plano en el servidor: mantenlo fuera del control de versiones y de carpetas públicas.

// --------------------------------------------------
// CONFIGURACIÓN
// --------------------------------------------------

const PROFILES = {
    oficina: ['💼', 'Ofimática', 'Word, Excel, correo, videollamadas', 3, 0, 8, 256],
    estudiante: ['🎓', 'Estudiante', 'Clases en línea, trabajos, multitarea', 4, 0, 16, 512],
    conta: ['📊', 'Contabilidad y finanzas', 'Hojas de cálculo grandes, ERP', 4, 0, 16, 512],
    marketing: ['📣', 'Marketing y redes', 'Canva, edición ligera, muchas pestañas', 5, 2, 16, 512],
    prog: ['💻', 'Programación', 'IDEs, Docker, máquinas virtuales', 6, 1, 16, 512],
    datos: ['🧠', 'Ciencia de datos e IA', 'Python, notebooks, modelos', 7, 4, 32, 1000],
    diseno: ['🎨', 'Diseño gráfico', 'Photoshop, Illustrator, Figma', 6, 4, 16, 512],
    foto: ['📷', 'Fotografía', 'Lightroom, retoque, archivos RAW', 7, 4, 32, 1000],
    video: ['🎬', 'Edición de video', 'Premiere, DaVinci, After Effects', 8, 6, 32, 1000],
    anim: ['🧊', 'Animación y 3D', 'Blender, Maya, render audiovisual', 8, 8, 32, 1000],
    arq: ['🏛️', 'Arquitectura y CAD', 'AutoCAD, Revit, SketchUp', 7, 5, 32, 1000],
    ing: ['⚙️', 'Ingeniería y simulación', 'MATLAB, SolidWorks, cálculo', 7, 4, 32, 512],
    musica: ['🎧', 'Producción musical', 'Ableton, Logic, muchos plugins', 7, 1, 32, 1000],
    gaming: ['🎮', 'Gaming y streaming', 'Juegos exigentes y transmisión', 7, 7, 16, 1000]
};

const LEVEL = {
    basico: ['Básico', 'Uso ligero, proyectos pequeños', -1],
    medio: ['Intermedio', 'Uso diario con carga media', 0],
    pro: ['Profesional', 'Trabajo pesado, plazos exigentes', 1]
};

const CPU = [
    [3, 'Básico', 'Office y web'],
    [5, 'Medio', 'Multitarea diaria'],
    [7, 'Alto', 'Trabajo creativo'],
    [9, 'Estación', 'Cargas extremas']
];

const GPU = [
    [0, 'Integrada', 'Sin tarjeta'],
    [3, 'Básica', 'Edición ligera'],
    [5, 'Media', 'Diseño y 3D básico'],
    [7, 'Alta', 'Video y render'],
    [9, 'Extrema', '3D y IA pesada']
];

const BRANDS = [
    'Apple', 'Dell', 'HP', 'Lenovo', 'ASUS', 'Acer',
    'MSI', 'Samsung', 'Microsoft', 'Razer', 'Gigabyte', 'LG'
];

const PRIOS = {
    bat: ['Batería', 'Dura todo el día'],
    scr: ['Pantalla', 'Resolución y color'],
    por: ['Portabilidad', 'Ligera y delgada'],
    erg: ['Ergonomía', 'Teclado y trackpad'],
    sil: ['Silencio', 'Fría y silenciosa'],
    upg: ['Ampliable', 'Cambiar RAM y disco'],
    prt: ['Conectividad', 'Puertos, HDMI, USB-C'],
    dur: ['Resistencia', 'Construcción sólida'],
    cam: ['Cámara y audio', 'Videollamadas claras'],
    gar: ['Garantía', 'Soporte técnico']
};

const KEYS = Object.keys(PRIOS);

const STEPS = [
    'Actividad',
    'Nivel',
    'Especificaciones',
    'Marcas',
    'Prioridades',
    'Formato',
    'Presupuesto',
    'Resumen'
];

const BUDGETS = [500, 800, 1200, 1800, 2500, 3500];

const TESTI = [
    ['Camila R.', 'Diseñadora gráfica', 'Tenía miedo de comprar mal. Me recomendaron una laptop con pantalla de color real y me ahorré horas comparando tiendas.'],
    ['Jorge M.', 'Desarrollador', 'Elegí programación, nivel profesional y en un minuto tenía tres opciones con 32 GB. Justo lo que buscaba.'],
    ['Valeria S.', 'Editora de video', 'La prioridad de pantalla y silencio cambió todo el resultado. Mi equipo renderiza sin sonar como avión.'],
    ['Andrés P.', 'Arquitecto', 'No sabía nada de procesadores. Usé "no sé, quiero ver opciones" y acerté con la primera propuesta.']
];


// --------------------------------------------------
// ESTADO
// --------------------------------------------------

const S = {
    view: 'landing',
    step: 0,

    profile: null,
    level: null,

    cpu: 5,
    gpu: 2,
    ram: 16,
    ssd: 512,

    brands: [],
    prios: [],

    format: 'cualquiera',
    budget: 1500,

    form: null,
    err: {}
};

const app = document.getElementById('app');

const $ = selector => document.querySelector(selector);

let tInt = null;


// --------------------------------------------------
// UTILIDADES
// --------------------------------------------------

const fmtSSD = value =>
    value >= 1000
        ? (value / 1000) + ' TB'
        : value + ' GB';

const usd = value =>
    '$' + Number(value).toLocaleString('en-US');

const snap = (value, options) =>
    options.reduce((a, b) =>
        Math.abs(b - value) < Math.abs(a - value) ? b : a
    );

const lab = (array, value) =>
    array.find(item =>
        item[0] === snap(value, array.map(x => x[0]))
    )[1];

const esc = value =>
    String(value ?? '').replace(/[&<>"']/g, character => ({
        '&': '&amp;',
        '<': '&lt;',
        '>': '&gt;',
        '"': '&quot;',
        "'": '&#39;'
    })[character]);

const blankForm = () => ({
    nombre: '',
    apellido: '',
    correo: '',
    telefono: '',
    notas: '',
    acepto: false,
    web: ''
});

const AC = {
    nombre: 'given-name',
    apellido: 'family-name',
    correo: 'email',
    telefono: 'tel'
};

const arrow = `
<svg viewBox="0 0 24 24"
     fill="none"
     stroke="currentColor"
     stroke-width="3"
     stroke-linecap="round"
     stroke-linejoin="round">
    <path d="M5 12h14M13 6l6 6-6 6"/>
</svg>
`;


// --------------------------------------------------
// CONFIGURACIÓN DE PERFIL
// --------------------------------------------------

function applyProfile() {
    const profile = PROFILES[S.profile];
    const adjustment = LEVEL[S.level][2];

    const clamp = (value, min, max) =>
        Math.max(min, Math.min(max, value));

    const RAM_OPTIONS = [8, 16, 32, 64];
    const SSD_OPTIONS = [256, 512, 1000, 2000];

    S.cpu = snap(
        profile[3] + adjustment * 2,
        [3, 5, 7, 9]
    );

    S.gpu = (
        profile[4] === 0 && adjustment <= 0
    )
        ? 0
        : snap(
            profile[4] + adjustment * 2,
            [0, 3, 5, 7, 9]
        );

    S.ram = RAM_OPTIONS[
        clamp(
            RAM_OPTIONS.indexOf(profile[5]) + adjustment,
            0,
            3
        )
    ];

    S.ssd = SSD_OPTIONS[
        clamp(
            SSD_OPTIONS.indexOf(profile[6]) + adjustment,
            0,
            3
        )
    ];
}

function toggle(array, value, max) {
    const index = array.indexOf(value);

    if (index >= 0) {
        array.splice(index, 1);
    } else if (!max || array.length < max) {
        array.push(value);
    }
}


// --------------------------------------------------
// LANDING PAGE
// --------------------------------------------------

function landing() {
    clearInterval(tInt);

    app.innerHTML = `
        <div class="heroBox">
            <div class="glow"></div>

            <section class="hero">
                <h1>Tu PC, a tu medida.</h1>

                <p>
                    Dinos a qué te dedicas y qué es importante para ti.
                    Recibe una cotización personalizada directamente
                    por WhatsApp.
                </p>

                <button class="cta" data-start>
                    QUIERO ARMAR MI PC AHORA ${arrow}
                </button>

                <div class="floaters">
                    <span>Diseño</span>
                    <span>Programación</span>
                    <span>Video</span>
                    <span>Animación 3D</span>
                    <span>Arquitectura</span>
                    <span>Música</span>
                    <span>Gaming</span>
                    <span>Ofimática</span>
                </div>
            </section>
        </div>

        <section class="sec reveal">
            <h2>Así funciona</h2>

            <p class="sub">
                Completa ocho pasos rápidos y recibe una
                cotización según tus necesidades.
            </p>

            <div class="grid">
                ${[
                    ['Tu actividad', 'Elige a qué te dedicas.'],
                    ['Tu nivel', 'Qué tan pesado es tu trabajo.'],
                    ['Especificaciones', 'Procesador, gráficos, RAM y disco.'],
                    ['Marcas', 'Las que prefieres, o ninguna.'],
                    ['Prioridades', 'Batería, pantalla, silencio…'],
                    ['Formato', 'Laptop, torre o mini PC.'],
                    ['Presupuesto', 'Cuánto quieres invertir en $.'],
                    ['Tu cotización', 'Recibe una propuesta personalizada.']
                ].map((item, index) => `
                    <div class="gc">
                        <em>${index + 1}</em>
                        <b>${item[0]}</b>
                        <span>${item[1]}</span>
                    </div>
                `).join('')}
            </div>
        </section>

        <section class="sec reveal">
            <h2>Lo que dicen quienes ya la armaron</h2>

            <p class="sub">
                Opiniones de ejemplo para esta demo.
            </p>

            <div class="stats">
                <div>
                    <b data-count="2400" data-suf="+">0</b>
                    <span>equipos recomendados</span>
                </div>

                <div>
                    <b data-count="98" data-suf="%">0</b>
                    <span>satisfacción</span>
                </div>

                <div>
                    <b data-count="3">0</b>
                    <span>propuestas por solicitud</span>
                </div>
            </div>

            <div class="quote" id="quote"></div>
            <div class="who" id="who"></div>
        </section>

        <section class="final reveal">
            <h2>Tu próxima PC está a unos clics.</h2>

            <button class="cta" data-start>
                QUIERO ARMAR MI PC AHORA ${arrow}
            </button>
        </section>
    `;

    setupReveal();
    showQuote(0);

    let quoteIndex = 0;

    tInt = setInterval(() => {
        quoteIndex = (quoteIndex + 1) % TESTI.length;
        showQuote(quoteIndex);
    }, 5000);
}


// --------------------------------------------------
// TESTIMONIOS
// --------------------------------------------------

function showQuote(index) {
    const testimonial = TESTI[index];

    if (!$('#quote')) return;

    $('#quote').innerHTML = `
        <span class="stars">★★★★★</span>

        <p>“${testimonial[2]}”</p>

        <b>${testimonial[0]}</b>

        <span style="color:var(--mute)">
            · ${testimonial[1]}
        </span>
    `;

    $('#who').innerHTML = TESTI.map((item, i) => `
        <button class="${i === index ? 'on' : ''}" data-q="${i}">
            <i>${item[0][0]}</i>

            <span>
                ${item[0]}
                <small>${item[1]}</small>
            </span>
        </button>
    `).join('');
}


// --------------------------------------------------
// ANIMACIONES DE LANDING
// --------------------------------------------------

function setupReveal() {
    const observer = new IntersectionObserver(entries => {
        entries.forEach(entry => {
            if (!entry.isIntersecting) return;

            entry.target.classList.add('in');

            entry.target.querySelectorAll('[data-count]').forEach(counter => {
                const number = +counter.dataset.count;
                const suffix = counter.dataset.suf || '';

                let start = null;

                const animate = timestamp => {
                    start = start || timestamp;

                    const progress = Math.min(
                        (timestamp - start) / 1400,
                        1
                    );

                    const value = Math.round(
                        number * (1 - Math.pow(1 - progress, 3))
                    );

                    counter.textContent =
                        value.toLocaleString('en-US') + suffix;

                    if (progress < 1) {
                        requestAnimationFrame(animate);
                    }
                };

                requestAnimationFrame(animate);
            });

            observer.unobserve(entry.target);
        });
    }, {
        threshold: 0.2
    });

    document.querySelectorAll('.reveal').forEach(element => {
        observer.observe(element);
    });
}


// --------------------------------------------------
// RESUMEN DE PREFERENCIAS
// --------------------------------------------------

function chips() {
    const values = [];

    if (S.profile) {
        values.push(PROFILES[S.profile][1]);
    }

    if (S.level) {
        values.push(LEVEL[S.level][0]);
    }

    if (S.step >= 3 && S.level) {
        values.push(
            `CPU ${lab(CPU, S.cpu)} · GPU ${lab(GPU, S.gpu)} · ${S.ram} GB · ${fmtSSD(S.ssd)}`
        );
    }

    if (S.step >= 4 && S.brands.length) {
        values.push(S.brands.join(', '));
    }

    if (S.step >= 5 && S.prios.length) {
        values.push(
            S.prios.map(key => PRIOS[key][0]).join(' + ')
        );
    }

    if (S.step >= 6) {
        values.push(
            S.format === 'cualquiera'
                ? 'Cualquier formato'
                : S.format
        );
    }

    if (S.step >= 7) {
        values.push('Hasta ' + usd(S.budget));
    }

    return values.map(value => `
        <span>${esc(value)}</span>
    `).join('');
}


// --------------------------------------------------
// COMPONENTES DEL WIZARD
// --------------------------------------------------

function grp(key, title, array, current) {
    return `
        <div class="sp">
            <h3>${title}</h3>

            <div class="pills">
                ${array.map(option => {
                    const value = Array.isArray(option)
                        ? option[0]
                        : option;

                    const label = Array.isArray(option)
                        ? option[1]
                        : key === 'ssd'
                            ? fmtSSD(option)
                            : option + ' GB';

                    const description = Array.isArray(option)
                        ? option[2]
                        : '';

                    const selected = snap(
                        current,
                        array.map(item =>
                            Array.isArray(item) ? item[0] : item
                        )
                    ) === value;

                    return `
                        <button
                            class="pill ${selected ? 'sel' : ''}"
                            data-spec="${key}"
                            data-v="${value}">

                            ${label}

                            ${description
                                ? `<small>${description}</small>`
                                : ''
                            }
                        </button>
                    `;
                }).join('')}
            </div>
        </div>
    `;
}


// --------------------------------------------------
// RESUMEN
// --------------------------------------------------

function summaryHTML() {
    return `
        <h2>Revisa tu configuración</h2>

        <p class="lead">
            Esta es la información que utilizaremos para
            preparar tu cotización personalizada.
        </p>

        <div class="summary">
            <div>
                <span>Actividad</span>
                <strong>${esc(PROFILES[S.profile][1])}</strong>
            </div>

            <div>
                <span>Nivel de uso</span>
                <strong>${esc(LEVEL[S.level][0])}</strong>
            </div>

            <div>
                <span>Procesador</span>
                <strong>${esc(lab(CPU, S.cpu))}</strong>
            </div>

            <div>
                <span>Tarjeta gráfica</span>
                <strong>${esc(lab(GPU, S.gpu))}</strong>
            </div>

            <div>
                <span>Memoria RAM</span>
                <strong>${S.ram} GB</strong>
            </div>

            <div>
                <span>Almacenamiento</span>
                <strong>${fmtSSD(S.ssd)} SSD</strong>
            </div>

            <div>
                <span>Marcas preferidas</span>
                <strong>${esc(S.brands.join(', ') || 'Sin preferencia')}</strong>
            </div>

            <div>
                <span>Prioridades</span>
                <strong>
                    ${esc(
                        S.prios.map(key => PRIOS[key][0]).join(', ')
                        || 'Sin prioridades específicas'
                    )}
                </strong>
            </div>

            <div>
                <span>Formato</span>
                <strong>
                    ${esc(
                        S.format === 'cualquiera'
                            ? 'Cualquier formato'
                            : S.format
                    )}
                </strong>
            </div>

            <div>
                <span>Presupuesto máximo</span>
                <strong>${usd(S.budget)}</strong>
            </div>
        </div>

        <p class="note">
            Puedes regresar a los pasos anteriores si deseas
            modificar alguna preferencia.
        </p>
    `;
}


// --------------------------------------------------
// FORMULARIO
// --------------------------------------------------

function fld(id, label, type, full = false, optional = false, placeholder = '') {
    const value = esc(S.form[id]);
    const bad = S.err[id] ? 'bad' : '';

    const control = id === 'notas'
        ? `
            <textarea
                id="f-${id}"
                data-f="${id}"
                rows="3"
                maxlength="500"
                placeholder="${placeholder}">${value}</textarea>
        `
        : `
            <input
                id="f-${id}"
                data-f="${id}"
                type="${type}"
                value="${value}"
                maxlength="${id === 'correo' ? 100 : 80}"
                autocomplete="${AC[id] || 'off'}"
                placeholder="${placeholder}">
        `;

    return `
        <div class="fld ${full ? 'full' : ''} ${bad}">
            <label for="f-${id}">
                ${label}

                ${optional
                    ? '<span style="color:var(--mute)">(opcional)</span>'
                    : ''
                }
            </label>

            ${control}

            <small>${esc(S.err[id] || '')}</small>
        </div>
    `;
}


function formHTML() {
    return `
        <h2>Déjanos tus datos</h2>

        <p class="lead">
            Ya tenemos tus preferencias. Completa tus datos
            para preparar tu solicitud de cotización.
        </p>

        <div class="form">

            ${fld('nombre', 'Nombre', 'text')}

            ${fld('apellido', 'Apellido', 'text')}

            ${fld('correo', 'Correo electrónico', 'email')}

            ${fld(
                'telefono',
                'Teléfono',
                'tel',
                false,
                false,
                '+505 8888 8888'
            )}

            ${fld(
                'notas',
                'Notas',
                'text',
                true,
                true,
                '¿Algo más que debamos saber?'
            )}

            <div class="full">
                <label class="chk">
                    <input
                        type="checkbox"
                        data-f="acepto"
                        ${S.form.acepto ? 'checked' : ''}>

                    <span>
                        Acepto que usen mis datos solo para
                        contactarme sobre esta solicitud.
                    </span>
                </label>

                <small style="color:#ff8a8a">
                    ${esc(S.err.acepto || '')}
                </small>
            </div>

            <input
                class="hp"
                data-f="web"
                tabindex="-1"
                autocomplete="off"
                aria-hidden="true"
                value="${esc(S.form.web)}">

        </div>

        ${S.err.general
            ? `<p class="gerr">${esc(S.err.general)}</p>`
            : ''
        }
    `;
}


// --------------------------------------------------
// VALIDACIÓN BÁSICA DEL FORMULARIO
// --------------------------------------------------

function validar() {
    const form = S.form;
    const errors = {};

    const digits = form.telefono.replace(/\D/g, '');

    if (!form.nombre.trim()) {
        errors.nombre = 'Escribe tu nombre.';
    }

    if (!form.apellido.trim()) {
        errors.apellido = 'Escribe tu apellido.';
    }

    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(form.correo.trim())) {
        errors.correo = 'Escribe un correo válido.';
    }

    if (digits.length < 7 || digits.length > 15) {
        errors.telefono = 'Teléfono no válido (7 a 15 dígitos).';
    }

    if (!form.acepto) {
        errors.acepto = 'Necesitamos tu autorización para contactarte.';
    }

    S.err = errors;

    return Object.keys(errors).length === 0;
}


// --------------------------------------------------
// WIZARD
// --------------------------------------------------

function wizard() {
    const step = S.step;

    let content = '';

    if (step === 0) {
        content = `
            <h2>¿A qué te dedicas?</h2>

            <p class="lead">
                Es la base de tu configuración.
            </p>

            <div class="opts">
                ${Object.entries(PROFILES).map(([key, profile]) => `
                    <button
                        class="opt ${S.profile === key ? 'sel' : ''}"
                        data-profile="${key}">

                        <span class="ic">${profile[0]}</span>
                        <strong>${profile[1]}</strong>
                        <span>${profile[2]}</span>
                    </button>
                `).join('')}
            </div>
        `;
    }

    else if (step === 1) {
        content = `
            <h2>¿Qué tan exigente es tu trabajo?</h2>

            <p class="lead">
                Sube o baja el punto de partida de cada componente.
            </p>

            <div class="opts">
                ${Object.entries(LEVEL).map(([key, level]) => `
                    <button
                        class="opt ${S.level === key ? 'sel' : ''}"
                        data-level="${key}">

                        <strong>${level[0]}</strong>
                        <span>${level[1]}</span>
                    </button>
                `).join('')}
            </div>
        `;
    }

    else if (step === 2) {
        content = `
            <h2>Ajusta las especificaciones</h2>

            <p class="lead">
                Partimos de lo recomendado para
                ${PROFILES[S.profile][1].toLowerCase()}.
                Toca para cambiar.
            </p>

            ${grp('cpu', 'Procesador', CPU, S.cpu)}

            ${grp('gpu', 'Tarjeta gráfica', GPU, S.gpu)}

            ${grp('ram', 'Memoria RAM', [8, 16, 32, 64], S.ram)}

            ${grp('ssd', 'Almacenamiento SSD', [256, 512, 1000, 2000], S.ssd)}
        `;
    }

    else if (step === 3) {
        content = `
            <h2>¿Alguna marca que prefieras?</h2>

            <p class="lead">
                Elige las que quieras o ninguna.
            </p>

            <div class="opts brands">
                ${BRANDS.map(brand => `
                    <button
                        class="opt ${S.brands.includes(brand) ? 'sel' : ''}"
                        data-brand="${brand}">
                        ${brand}
                    </button>
                `).join('')}
            </div>
        `;
    }

    else if (step === 4) {
        content = `
            <h2>¿Qué es lo más importante para ti?</h2>

            <p class="lead">
                Elige hasta 3 prioridades.
            </p>

            <div class="opts">
                ${KEYS.map(key => `
                    <button
                        class="opt ${S.prios.includes(key) ? 'sel' : ''}"
                        data-prio="${key}">

                        <strong>${PRIOS[key][0]}</strong>
                        <span>${PRIOS[key][1]}</span>
                    </button>
                `).join('')}
            </div>
        `;
    }

    else if (step === 5) {
        content = `
            <h2>¿Qué formato prefieres?</h2>

            <p class="lead">
                ¿Dónde y cómo vas a utilizar tu equipo?
            </p>

            <div class="opts">
                ${[
                    ['laptop', '💻', 'Laptop', 'Te la llevas contigo'],
                    ['torre', '🖥️', 'Torre', 'Más potencia por dólar'],
                    ['mini', '📦', 'Mini PC', 'Pequeña y silenciosa'],
                    ['cualquiera', '✨', 'Cualquiera', 'Muéstrame lo mejor']
                ].map(option => `
                    <button
                        class="opt ${S.format === option[0] ? 'sel' : ''}"
                        data-format="${option[0]}">

                        <span class="ic">${option[1]}</span>
                        <strong>${option[2]}</strong>
                        <span>${option[3]}</span>
                    </button>
                `).join('')}
            </div>
        `;
    }

    else if (step === 6) {
        content = `
            <h2>¿Cuánto quieres invertir?</h2>

            <p class="lead">
                Presupuesto máximo en dólares.
            </p>

            <div class="big" id="budV">
                ${usd(S.budget)}
            </div>

            <input
                type="range"
                id="bud"
                min="400"
                max="4000"
                step="50"
                value="${S.budget}"
                aria-label="Presupuesto en dólares">

            <div class="pills">
                ${BUDGETS.map(value => `
                    <button
                        class="pill ${S.budget === value ? 'sel' : ''}"
                        data-bud="${value}">
                        Hasta ${usd(value)}
                    </button>
                `).join('')}
            </div>
        `;
    }

    else if (step === 7) {
        content = summaryHTML();
    }

    else {
        content = formHTML();
    }

    const disabled =
        (step === 0 && !S.profile) ||
        (step === 1 && !S.level);

    app.innerHTML = `
        <div class="wiz">

            <div class="prog">
                ${STEPS.map((_, index) => `
                    <i class="${index <= step ? 'on' : ''}"></i>
                `).join('')}
            </div>

            <div class="count">
                ${step === 8
                    ? 'Último paso · Cotización formal'
                    : `Paso ${step + 1} de ${STEPS.length} · ${STEPS[step]}`
                }
            </div>

            <div class="chips">
                ${chips()}
            </div>

            <div class="enter">
                ${content}
            </div>
        </div>

        <div class="bar">
            <div>
                <button class="btn" id="back">
                    ${step === 0 ? 'Inicio' : 'Atrás'}
                </button>

                ${
                    step >= 1 && step < 7
                        ? '<button class="link" id="skip">No sé, quiero recibir asesoría</button>'
                        : '<span></span>'
                }

                <button
                    class="btn pri"
                    id="next"
                    ${disabled ? 'disabled' : ''}>
                    ${step === 8 ? 'Enviar solicitud' : 'Continuar'}
                </button>
            </div>
        </div>
    `;

    // Botón atrás
    $('#back').onclick = () => {
        if (step === 0) {
            S.view = 'landing';
            landing();
        } else {
            S.step--;
            wizard();
        }

        window.scrollTo(0, 0);
    };

    // Botón continuar
    $('#next').onclick = () => {
        if (step === 8) {
            enviar();
            return;
        }

        S.step++;
        wizard();

        window.scrollTo(0, 0);
    };

    // Saltar especificaciones y continuar con valores predeterminados
    const skip = $('#skip');

    if (skip) {
        skip.onclick = () => {
            if (!S.level) {
                S.level = 'medio';
                applyProfile();
            }

            S.step = 7;
            wizard();

            window.scrollTo(0, 0);
        };
    }
}


// --------------------------------------------------
// ACTUALIZACIÓN DEL WIZARD
// --------------------------------------------------

function soft() {
    const position = scrollY;

    wizard();

    const element = $('.enter');

    if (element) {
        element.style.animation = 'none';
    }

    window.scrollTo(0, position);
}


// --------------------------------------------------
// ENVÍO DE SOLICITUD
// --------------------------------------------------

async function enviar() {
    if (!validar()) {
        wizard();

        const input = document.querySelector(
            '.fld.bad input, .fld.bad textarea'
        );

        if (input) input.focus();

        return;
    }

    const button = $('#next');

    button.disabled = true;
    button.textContent = 'Enviando…';

    // Reservamos la pestaña durante el clic del usuario.
    // Así reducimos el riesgo de que el navegador bloquee WhatsApp.
    const whatsappWindow = window.open('about:blank', '_blank');

    const closeWindow = () => {
        if (whatsappWindow && !whatsappWindow.closed) {
            whatsappWindow.close();
        }
    };

    const body = {
        perfil: S.profile,
        nivel: S.level || 'medio',

        cpu: S.cpu,
        gpu: S.gpu,
        ram: S.ram,
        ssd: S.ssd,

        marcas: S.brands,
        prioridades: S.prios,

        formato: S.format,
        presupuesto: S.budget,

        ...S.form
    };

    try {
        const response = await fetch('/api/solicitud', {
            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify(body)
        });

        const data = await response.json();

        if (!response.ok) {
            closeWindow();

            S.err = data.errores || {
                general: 'No se pudo procesar tu solicitud.'
            };

            wizard();

            return;
        }

        confirmacion(data, whatsappWindow);

    } catch (error) {
        console.error('Error enviando solicitud:', error);

        closeWindow();

        S.err = {
            general: 'No se pudo conectar con el servidor. Intenta nuevamente.'
        };

        wizard();
    }
}


// --------------------------------------------------
// CONFIRMACIÓN
// --------------------------------------------------

function confirmacion(data, whatsappWindow) {
    S.view = 'done';

    window.scrollTo(0, 0);

    const url = /^https:\/\/wa\.me\/\d+\?text=/.test(
        data.whatsapp_url || ''
    )
        ? data.whatsapp_url
        : '';

    if (url && whatsappWindow && !whatsappWindow.closed) {
        whatsappWindow.location.href = url;
    } else if (whatsappWindow && !whatsappWindow.closed) {
        whatsappWindow.close();
    }

    app.innerHTML = `
        <div class="wiz enter">

            <h2>¡Solicitud lista!</h2>

            <p class="lead">
                Gracias, ${esc(S.form.nombre)}.

                ${
                    url
                        ? 'Abrimos WhatsApp con tu solicitud. Solo necesitas pulsar Enviar.'
                        : 'Recibimos tus datos, pero WhatsApp no está configurado correctamente. Puedes contactarnos directamente.'
                }
            </p>

            ${
                url
                    ? `
                        <button
                            class="cta"
                            data-open
                            data-url="${esc(url)}">
                            CONTINUAR A WHATSAPP ${arrow}
                        </button>
                    `
                    : ''
            }

            <div class="msg">
                ${esc(data.mensaje)}
            </div>

            <div style="margin-top:26px;display:flex;gap:10px;flex-wrap:wrap">
                <button class="btn" id="rs">
                    Armar otra PC
                </button>
            </div>

        </div>
    `;

    $('#rs').onclick = reiniciar;
}


// --------------------------------------------------
// REINICIAR
// --------------------------------------------------

function reiniciar() {
    Object.assign(S, {
        view: 'landing',
        step: 0,

        profile: null,
        level: null,

        cpu: 5,
        gpu: 2,
        ram: 16,
        ssd: 512,

        brands: [],
        prios: [],

        format: 'cualquiera',
        budget: 1500,

        err: {},
        form: blankForm()
    });

    landing();

    window.scrollTo(0, 0);
}


// --------------------------------------------------
// EVENTOS GLOBALES
// --------------------------------------------------

document.addEventListener('click', event => {
    const button = event.target.closest('button');

    if (!button) return;

    const data = button.dataset;

    // Iniciar
    if (data.start !== undefined) {
        S.view = 'wizard';
        S.step = 0;

        clearInterval(tInt);

        wizard();

        window.scrollTo(0, 0);

        return;
    }

    // Testimonios
    if (data.q !== undefined) {
        showQuote(+data.q);
        return;
    }

    // Abrir WhatsApp
    if (data.open !== undefined) {
        if (/^https:\/\/wa\.me\/\d+\?text=/.test(data.url || '')) {
            window.open(data.url, '_blank', 'noopener');
        }

        return;
    }

    if (S.view !== 'wizard') return;

    // Actividad
    if (data.profile) {
        S.profile = data.profile;
        S.level = null;

        soft();
    }

    // Nivel
    else if (data.level) {
        S.level = data.level;

        applyProfile();

        soft();
    }

    // Especificaciones
    else if (data.spec) {
        S[data.spec] = +data.v;

        soft();
    }

    // Marcas
    else if (data.brand) {
        toggle(S.brands, data.brand);

        soft();
    }

    // Prioridades
    else if (data.prio) {
        toggle(S.prios, data.prio, 3);

        soft();
    }

    // Formato
    else if (data.format) {
        S.format = data.format;

        soft();
    }

    // Presupuesto
    else if (data.bud) {
        S.budget = +data.bud;

        soft();
    }
});


// --------------------------------------------------
// EVENTOS DE FORMULARIO
// --------------------------------------------------

document.addEventListener('input', event => {
    const field = event.target.dataset?.f;

    if (field) {
        S.form[field] = event.target.type === 'checkbox'
            ? event.target.checked
            : event.target.value;

        if (S.err[field]) {
            delete S.err[field];

            const wrapper = event.target.closest('.fld');

            if (wrapper) {
                wrapper.classList.remove('bad');

                const message = wrapper.querySelector('small');

                if (message) {
                    message.textContent = '';
                }
            }
        }

        return;
    }

    if (event.target.id === 'bud') {
        S.budget = +event.target.value;

        $('#budV').textContent = usd(S.budget);
    }
});


// --------------------------------------------------
// INICIO
// --------------------------------------------------

S.form = blankForm();

landing();
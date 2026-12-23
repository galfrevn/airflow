import type { Shape } from "@/lib/solids/renderer";
import type { Lang } from "@/lib/copy";

export type Feature = { shape: Shape; glyph?: string; title: string; body: string };
export type Script = {
  label: string;
  request: string;
  spoken: string[];
  steps: string[];
  opensBrowserAt: number;
  showsWeatherAt: number;
  opensNotesAt: number;
  menus: string[];
  clock: string;
  browser: { app: string; address: string; place: string; day: string; degrees: string; forecast: string; hours: string[] };
  notes: { app: string; title: string; line: string };
  bubble: { rest: string; acting: string; count: string; done: string };
};
export type PanelWords = { ready: string; workingIn: string; of: string; watching: string; stop: string; stopHint: string; footer: string[] };
export type Request = { short: string; said: string; app: string; steps: { name: string; at: number }[] };
export type ShowWords = {
  talking: { done: string; requests: Request[] };
  leaving: { local: string; cloud: string; voice: string; window: string; stays: string; text: string; picture: string; audio: string; planner: string; conversation: string };
  stopping: { request: string; working: string; stopped: string; press: string; again: string };
  gone: { line: string; back: string };
};
export type DownloadWords = { mac: string; requires: string; soon: string };
export type NavWords = { benchmarks: string; stars: string; appearance: string };
type Stop = { label: string; meta: string; detail: string };
export type FocusWords = {
  title: [string, string];
  body: string;
  diagram: string;
  sources: Stop[];
  core: string;
  outcomes: [Stop, Stop, Stop];
  pillars: { title: string; body: string }[];
  more: string;
};
export type BuildWords = { title: string; text: string; button: string; window: string; cloud: string; key: string; piece: string; diagram: string; done: string };
export type Words = {
  build: BuildWords;
  eggs: { cloud: string; moon: string; tree: string };
  headline: [string, string];
  summary: string;
  nav: NavWords;
  download: DownloadWords;
  talk: { title: string; body: string };
  features: Feature[];
  script: Script;
  panel: PanelWords;
  show: ShowWords;
  focus: FocusWords;
  foot: { license: string; numbers: string; made: string; otherLanguage: string };
};

const en: Words = {
  build: { title: "Writing the title", text: "Adding the text", button: "Placing the button", window: "Moving the window", cloud: "Bringing the cloud", key: "Placing the key", piece: "Placing a piece", diagram: "Drawing the diagram", done: "Done" },
  eggs: { cloud: "Change the weather", moon: "Bring the day back", tree: "Shake the tree" },
  headline: ["You speak.", "Your computer does."],
  summary: "An open source voice agent for the Mac. It can start before you finish the sentence.",
  nav: { benchmarks: "Benchmarks", stars: "stars", appearance: "Dark mode" },
  download: { mac: "Download for macOS", requires: "macOS 14 or later, Apple silicon", soon: "soon" },
  talk: { title: "Talk to this page", body: "Hold the key and ask for a change." },
  features: [
    { shape: "cursor", title: "It acts while you talk", body: "It can start before you finish." },
    { shape: "lock", title: "It listens on your computer", body: "You choose what leaves it." },
    { shape: "key", glyph: "esc", title: "Escape twice to stop", body: "Whatever it is doing." },
  ],
  script: {
    label: "Illustration: while someone says a sentence, Airflow opens a browser, looks up the weather and then writes a note.",
    request: "Open Safari, look up tomorrow’s weather and write in Notes: bring an umbrella",
    spoken: ["Open", "Safari,", "look", "up", "tomorrow’s", "weather", "and", "write", "in", "Notes:", "bring", "an", "umbrella"],
    steps: ["Open Safari", "Look up tomorrow’s weather", "Write the note"],
    opensBrowserAt: 2, showsWeatherAt: 6, opensNotesAt: 10,
    menus: ["File", "Edit", "View", "Window", "Help"],
    clock: "Wed 10:24",
    browser: { app: "Safari", address: "weather tomorrow", place: "Buenos Aires", day: "Tomorrow", degrees: "17°", forecast: "Rain in the afternoon", hours: ["9", "12", "15", "18", "21"] },
    notes: { app: "Notes", title: "Tomorrow", line: "bring an umbrella" },
    bubble: { rest: "Hold ⌥ to speak", acting: "Writing in Notes", count: "3 of 3", done: "Done" },
  },
  panel: {
    ready: "Ready", workingIn: "Working in", of: "of", watching: "Seeing the window", stop: "Stop", stopHint: "or esc twice",
    footer: ["Settings", "How to use", "Quit"],
  },
  show: {
    talking: {
      done: "Done",
      requests: [
        { short: "Notes", said: "Open Notes and type hello", app: "Notes", steps: [{ name: "Open Notes", at: 2 }, { name: "Type “hello”", at: 6 }] },
        { short: "Photos", said: "Rename these photos and put them in a new folder", app: "Finder", steps: [{ name: "Rename 5 photos", at: 4 }, { name: "Make the folder", at: 9 }, { name: "Move them in", at: 11 }] },
        { short: "Table", said: "Book a table for four on Friday around eight", app: "Safari", steps: [{ name: "Four people", at: 5 }, { name: "Friday", at: 7 }, { name: "8:30, eight is full", at: 10 }] },
      ],
    },
    leaving: { local: "All on this Mac", cloud: "Using your provider", voice: "Your voice", window: "The window", stays: "Stays here", text: "Sent as text", picture: "Text and picture", audio: "Audio is sent", planner: "Cloud planner", conversation: "Live conversation" },
    stopping: { request: "Move everything to the archive", working: "Working in Finder", stopped: "Stopped", press: "Press esc twice", again: "Start again" },
    gone: { line: "Airflow is gone.", back: "Call it back" },
  },
  focus: {
    title: ["Listening is easy.", "Getting it right is not."],
    body: "Any voice demo can surprise you once. We work on what happens between your sentence and the click.",
    diagram: "Diagram: your voice, the window and the rules go into Airflow, which acts, checks the result, or stops when something changed.",
    sources: [
      { label: "Your voice", meta: "Transcribed here", detail: "The microphone is transcribed on your Mac" },
      { label: "The window", meta: "Controls and text", detail: "What is on the screen right now" },
      { label: "The rules", meta: "No model", detail: "Everyday commands, decided on your Mac" },
    ],
    core: "Picks a target and checks it again",
    outcomes: [
      { label: "Acts", meta: "Clicks, types, opens", detail: "Often before the sentence ends" },
      { label: "Checks", meta: "Reads it back", detail: "Looks at what the action left" },
      { label: "Stops", meta: "If it changed", detail: "No click on a button it cannot verify" },
    ],
    pillars: [
      { title: "No waiting", body: "0.31 s from the last word to the screen, microphone delay aside." },
      { title: "No blind clicks", body: "It looks again before it presses. If the button changed, it skips it." },
      { title: "No made-up numbers", body: "We publish every full run, the bad ones too." },
    ],
    more: "See the benchmarks",
  },
  foot: { license: "Open source, Apache 2.0", numbers: "Benchmarks", made: "Made by galfrevn", otherLanguage: "Español" },
};

const es: Words = {
  build: { title: "Escribiendo el título", text: "Agregando el texto", button: "Poniendo el botón", window: "Moviendo la ventana", cloud: "Trayendo la nube", key: "Poniendo la tecla", piece: "Poniendo una pieza", diagram: "Dibujando el diagrama", done: "Listo" },
  eggs: { cloud: "Cambiar el clima", moon: "Que vuelva el día", tree: "Sacudir el árbol" },
  headline: ["Vos hablás.", "Tu computadora lo hace."],
  summary: "Un agente de voz de código abierto para la Mac. Puede empezar antes de que termines la frase.",
  nav: { benchmarks: "Benchmarks", stars: "estrellas", appearance: "Modo oscuro" },
  download: { mac: "Descargar para macOS", requires: "macOS 14 o posterior, Apple silicon", soon: "pronto" },
  talk: { title: "Hablale a esta página", body: "Mantené la tecla y pedile un cambio." },
  features: [
    { shape: "cursor", title: "Actúa mientras hablás", body: "Puede empezar antes de que termines." },
    { shape: "lock", title: "Te escucha en tu computadora", body: "Vos elegís qué sale de ella." },
    { shape: "key", glyph: "esc", title: "Escape dos veces y frena", body: "Haga lo que haga." },
  ],
  script: {
    label: "Ilustración: mientras alguien dice una frase, Airflow abre un navegador, busca el clima y después escribe una nota.",
    request: "Abrí Safari, buscá el clima de mañana y anotá en Notas: llevar paraguas",
    spoken: ["Abrí", "Safari,", "buscá", "el", "clima", "de", "mañana", "y", "anotá", "en", "Notas:", "llevar", "paraguas"],
    steps: ["Abrir Safari", "Buscar el clima de mañana", "Escribir la nota"],
    opensBrowserAt: 2, showsWeatherAt: 7, opensNotesAt: 11,
    menus: ["Archivo", "Edición", "Visualización", "Ventana", "Ayuda"],
    clock: "Mié 10:24",
    browser: { app: "Safari", address: "clima mañana", place: "Buenos Aires", day: "Mañana", degrees: "17°", forecast: "Lluvia por la tarde", hours: ["9", "12", "15", "18", "21"] },
    notes: { app: "Notas", title: "Mañana", line: "llevar paraguas" },
    bubble: { rest: "Mantené ⌥ para hablar", acting: "Escribiendo en Notas", count: "3 de 3", done: "Listo" },
  },
  panel: {
    ready: "Listo", workingIn: "Trabajando en", of: "de", watching: "Viendo la ventana", stop: "Frenar", stopHint: "o esc dos veces",
    footer: ["Ajustes", "Cómo se usa", "Salir"],
  },
  show: {
    talking: {
      done: "Listo",
      requests: [
        { short: "Notas", said: "Abrí Notas y escribí hola", app: "Notas", steps: [{ name: "Abrir Notas", at: 2 }, { name: "Escribir «hola»", at: 6 }] },
        { short: "Fotos", said: "Renombrá estas fotos y ponelas en una carpeta nueva", app: "Finder", steps: [{ name: "Renombrar 5 fotos", at: 4 }, { name: "Crear la carpeta", at: 9 }, { name: "Moverlas adentro", at: 11 }] },
        { short: "Mesa", said: "Reservá una mesa para cuatro el viernes a las ocho", app: "Safari", steps: [{ name: "Cuatro personas", at: 5 }, { name: "Viernes", at: 7 }, { name: "8:30, a las 8 está lleno", at: 11 }] },
      ],
    },
    leaving: { local: "Todo en esta Mac", cloud: "Usa tu proveedor", voice: "Tu voz", window: "La ventana", stays: "Se queda acá", text: "Sale como texto", picture: "Texto e imagen", audio: "Sale el audio", planner: "Planificador en la nube", conversation: "Conversación en vivo" },
    stopping: { request: "Mové todo al archivo", working: "Trabajando en Finder", stopped: "Frenado", press: "Apretá esc dos veces", again: "Empezar de nuevo" },
    gone: { line: "Airflow se fue.", back: "Que vuelva" },
  },
  focus: {
    title: ["Escuchar es fácil.", "Acertar, no."],
    body: "Cualquier demo de voz sorprende una vez. Nosotros trabajamos en lo que pasa entre tu frase y el clic.",
    diagram: "Diagrama: tu voz, la ventana y las reglas entran en Airflow, que actúa, comprueba el resultado o frena cuando algo cambió.",
    sources: [
      { label: "Tu voz", meta: "Se transcribe acá", detail: "El micrófono se transcribe en tu Mac" },
      { label: "La ventana", meta: "Controles y texto", detail: "Lo que hay en la pantalla en este momento" },
      { label: "Las reglas", meta: "Sin modelo", detail: "Órdenes de todos los días, decididas en tu Mac" },
    ],
    core: "Elige un objetivo y lo vuelve a comprobar",
    outcomes: [
      { label: "Actúa", meta: "Clic, texto, apps", detail: "Muchas veces antes de que termine la frase" },
      { label: "Comprueba", meta: "Lee el resultado", detail: "Mira lo que dejó la acción" },
      { label: "Frena", meta: "Si algo cambió", detail: "No hace clic en un botón que no puede comprobar" },
    ],
    pillars: [
      { title: "Sin esperas", body: "0,31 s de la última palabra a la pantalla, sin contar el micrófono." },
      { title: "Sin clics a ciegas", body: "Vuelve a mirar antes de apretar. Si el botón cambió, no hace clic." },
      { title: "Sin números inventados", body: "Publicamos todas las corridas completas, también las malas." },
    ],
    more: "Ver los benchmarks",
  },
  foot: { license: "Código abierto, Apache 2.0", numbers: "Benchmarks", made: "Hecho por galfrevn", otherLanguage: "English" },
};

export const WORDS: Record<Lang, Words> = { en, es };

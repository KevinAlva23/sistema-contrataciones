<script setup>
import { onMounted, ref } from "vue";

const CLAVE_TOKEN = "token_portal";
const token = ref(sessionStorage.getItem(CLAVE_TOKEN) || "");
const modo = ref("login");
const vacantes = ref([]);
const perfil = ref(null);
const cv = ref(null);
const error = ref("");
const exito = ref("");
const ocupado = ref(false);
const form = ref({ nombre: "", email: "", telefono: "", clave: "", vacante_id: "", aviso_privacidad: false });
const edicion = ref({ nombre: "", telefono: "" });

function guardar(t) {
  token.value = t;
  if (t) sessionStorage.setItem(CLAVE_TOKEN, t);
  else sessionStorage.removeItem(CLAVE_TOKEN);
}

function salir() {
  guardar("");
  perfil.value = null;
  cv.value = null;
}

async function llamar(ruta, { metodo = "GET", cuerpo, archivo } = {}) {
  const cab = {};
  if (token.value) cab.Authorization = `Bearer ${token.value}`;
  let body;
  if (archivo) {
    body = new FormData();
    body.append("archivo", archivo);
  } else if (cuerpo !== undefined) {
    cab["Content-Type"] = "application/json";
    body = JSON.stringify(cuerpo);
  }
  let r;
  try {
    r = await fetch(`/api/portal${ruta}`, { method: metodo, headers: cab, body });
  } catch {
    throw new Error("No hay conexión con el servidor");
  }
  if (r.status === 401 && token.value) {
    salir();
    throw new Error("Tu sesión caducó. Inicia sesión de nuevo.");
  }
  const datos = await r.json().catch(() => null);
  if (!r.ok) {
    const det = datos?.detail;
    throw new Error(Array.isArray(det) ? det.map((x) => x.msg).join(". ") : det || "Ocurrió un error");
  }
  return datos;
}

async function intentar(accion, mensaje = "") {
  error.value = "";
  exito.value = "";
  ocupado.value = true;
  try {
    await accion();
    exito.value = mensaje;
  } catch (e) {
    error.value = e.message;
  } finally {
    ocupado.value = false;
  }
}

async function cargarPerfil() {
  perfil.value = await llamar("/yo");
  cv.value = await llamar("/cv/info");
  edicion.value = { nombre: perfil.value.nombre, telefono: perfil.value.telefono };
}

function entrar() {
  return intentar(async () => {
    const r = await llamar("/login", {
      metodo: "POST",
      cuerpo: { email: form.value.email, clave: form.value.clave },
    });
    guardar(r.token);
    await cargarPerfil();
  });
}

function registrarse() {
  return intentar(async () => {
    const r = await llamar("/registro", {
      metodo: "POST",
      cuerpo: { ...form.value, vacante_id: Number(form.value.vacante_id) },
    });
    guardar(r.token);
    await cargarPerfil();
  });
}

function guardarDatos() {
  return intentar(async () => {
    perfil.value = await llamar("/yo", { metodo: "PATCH", cuerpo: { ...edicion.value } });
  }, "Datos actualizados");
}

function subirCv(ev) {
  const archivo = ev.target.files[0];
  ev.target.value = "";
  if (!archivo) return;
  if (archivo.size > 5 * 1024 * 1024) {
    error.value = "El PDF no debe superar 5 MB";
    return;
  }
  return intentar(async () => {
    await llamar("/cv", { metodo: "POST", archivo });
    await cargarPerfil();
  }, "CV adjuntado");
}

const fecha = (s) => new Date(s + "Z").toLocaleDateString("es-MX", { dateStyle: "long" });

onMounted(async () => {
  try {
    vacantes.value = await llamar("/vacantes");
    if (token.value) await cargarPerfil();
  } catch (e) {
    error.value = e.message;
  }
});
</script>

<template>
  <main class="portal">
    <header class="portal-cab">
      <div class="marca"><span class="punto" /> Talento · Candidatos</div>
      <button v-if="perfil" class="btn" @click="salir">Salir</button>
    </header>

    <section v-if="perfil" class="portal-caja">
      <h1>Hola, {{ perfil.nombre }}</h1>
      <p>
        Vacante: <b>{{ perfil.vacante }}</b><br />
        Estado de tu postulación: <b>{{ perfil.estado }}</b><br />
        <small class="tenue">Registrada el {{ fecha(perfil.registrado) }}</small>
      </p>

      <h2>Mis datos</h2>
      <form class="portal-form" @submit.prevent="guardarDatos">
        <label>Nombre<input v-model="edicion.nombre" required maxlength="120" /></label>
        <label>Teléfono (10 dígitos)<input v-model="edicion.telefono" required pattern="\d{10}" inputmode="numeric" /></label>
        <p class="tenue">Correo: {{ perfil.email }}</p>
        <button class="btn primario" :disabled="ocupado">Guardar cambios</button>
      </form>

      <h2>Mi currículum (PDF)</h2>
      <p v-if="cv">
        <b>{{ cv.nombre }}</b> · {{ Math.max(1, Math.round(cv.tamano / 1024)) }} KB
      </p>
      <p v-else class="tenue">Aún no has adjuntado tu CV.</p>
      <label class="btn">
        {{ cv ? "Reemplazar PDF" : "Adjuntar PDF" }}
        <input type="file" accept="application/pdf,.pdf" hidden @change="subirCv" />
      </label>
    </section>

    <section v-else class="portal-caja">
      <h1>{{ modo === "login" ? "Entrar a mi cuenta" : "Crear cuenta y postularme" }}</h1>
      <form class="portal-form" @submit.prevent="modo === 'login' ? entrar() : registrarse()">
        <template v-if="modo === 'registro'">
          <label>Nombre completo<input v-model="form.nombre" required maxlength="120" autocomplete="name" /></label>
          <label>Teléfono (10 dígitos)<input v-model="form.telefono" required pattern="\d{10}" inputmode="numeric" autocomplete="tel" /></label>
          <label>
            Vacante
            <select v-model="form.vacante_id" required>
              <option value="" disabled>Elige una vacante</option>
              <option v-for="v in vacantes" :key="v.id" :value="v.id">{{ v.titulo }} ({{ v.area }})</option>
            </select>
          </label>
        </template>
        <label>Correo<input v-model="form.email" type="email" required autocomplete="email" /></label>
        <label>
          Contraseña
          <input v-model="form.clave" type="password" required :autocomplete="modo === 'login' ? 'current-password' : 'new-password'" />
        </label>
        <p v-if="modo === 'registro'" class="tenue">Mínimo 10 caracteres, con mayúsculas, minúsculas y números.</p>
        <label v-if="modo === 'registro'" class="casilla">
          <input v-model="form.aviso_privacidad" type="checkbox" required />
          <span>Acepto el aviso de privacidad y el tratamiento de mis datos para este proceso de selección.</span>
        </label>
        <button class="btn primario" :disabled="ocupado">
          {{ modo === "login" ? "Entrar" : "Crear cuenta" }}
        </button>
      </form>
      <p>
        <button class="btn" type="button" @click="modo = modo === 'login' ? 'registro' : 'login'; error = ''">
          {{ modo === "login" ? "No tengo cuenta: registrarme" : "Ya tengo cuenta: entrar" }}
        </button>
      </p>
    </section>

    <p v-if="error" class="error" role="alert">{{ error }}</p>
    <p v-if="exito" class="ok" role="status">{{ exito }}</p>
  </main>
</template>

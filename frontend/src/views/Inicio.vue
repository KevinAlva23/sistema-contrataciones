<script setup>
import { computed, onMounted, ref } from "vue";
import { api, aviso, fecha, NOMBRES, puede, store } from "../store";

const emit = defineEmits(["ir"]);
const DIAS_SIN_AVANCE = 7;
const FINALES = ["contratado", "rechazado"];

const candidatos = ref([]);
const vacantes = ref([]);
const movimientos = ref([]);
const cargando = ref(true);

const hoy = new Date().toLocaleDateString("es-MX", { dateStyle: "full" });
const hace = (s) => Math.floor((Date.now() - new Date(s + "Z").getTime()) / 86400000);

onMounted(async () => {
  try {
    const [c, v] = await Promise.all([api("/candidatos"), api("/vacantes")]);
    candidatos.value = c;
    vacantes.value = v;
    if (puede("aud")) movimientos.value = await api("/bitacora?limite=8");
  } catch (e) {
    aviso(e.message);
  } finally {
    cargando.value = false;
  }
});

const activos = computed(() => candidatos.value.filter((c) => !FINALES.includes(c.estado)));
const contratados = computed(() => candidatos.value.filter((c) => c.estado === "contratado").length);
const conversion = computed(() =>
  candidatos.value.length ? Math.round((contratados.value / candidatos.value.length) * 100) : 0,
);
const abiertas = computed(() => vacantes.value.filter((v) => v.abierta).length);
const estancados = computed(() =>
  activos.value
    .map((c) => ({ ...c, dias: hace(c.actualizado) }))
    .filter((c) => c.dias >= DIAS_SIN_AVANCE)
    .sort((a, b) => b.dias - a.dias),
);
const embudo = computed(() =>
  (store.config?.etapas || []).map((k) => [k, candidatos.value.filter((c) => c.estado === k).length]),
);
const maximo = computed(() => Math.max(1, ...embudo.value.map(([, n]) => n)));

async function exportar() {
  try {
    const b = await api("/candidatos/exportar", { blob: true });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(b);
    a.download = "candidatos.csv";
    a.click();
    URL.revokeObjectURL(a.href);
    aviso("Exportación lista");
  } catch (e) {
    aviso(e.message);
  }
}

const atajos = computed(() =>
  [
    puede("edit") && { t: "Registrar candidato", d: "Ve al tablero y usa el botón + Candidato", ir: "tablero" },
    puede("edit") && { t: "Nueva vacante", d: "Define el puesto y su área", ir: "vacantes" },
    puede("aud") && { t: "Exportar CSV", d: "Descarga todos los candidatos", accion: exportar },
    puede("aud") && { t: "Reportes", d: "Embudo, vacantes y registros por mes", ir: "reportes" },
    puede("aud") && { t: "Bitácora", d: "Quién hizo qué y cuándo", ir: "bitacora" },
    puede("usuarios") && { t: "Usuarios", d: "Cuentas y permisos", ir: "usuarios" },
  ].filter(Boolean),
);
function usar(a) {
  if (a.ir) emit("ir", a.ir);
  else a.accion();
}
</script>

<template>
  <div class="cabecera">
    <h1 class="titulo">Hola, {{ store.usuario.nombre }}</h1>
    <span class="tenue">{{ hoy }}</span>
  </div>
  <p v-if="cargando" class="tenue">Cargando…</p>
  <template v-else>
    <div class="kpis">
      <div class="kpi"><b>{{ candidatos.length }}</b><span>Candidatos</span></div>
      <div class="kpi"><b>{{ activos.length }}</b><span>En proceso</span></div>
      <div class="kpi"><b>{{ contratados }}</b><span>Contratados</span></div>
      <div class="kpi"><b>{{ conversion }}%</b><span>Conversión</span></div>
      <div class="kpi"><b>{{ abiertas }}</b><span>Vacantes abiertas</span></div>
      <div class="kpi alerta"><b>{{ estancados.length }}</b><span>Sin avance &gt; {{ DIAS_SIN_AVANCE }} días</span></div>
    </div>

    <h2 class="subtitulo">Accesos rápidos</h2>
    <div class="atajos">
      <button v-for="a in atajos" :key="a.t" class="atajo" @click="usar(a)">
        <b>{{ a.t }}</b><small>{{ a.d }}</small>
      </button>
    </div>

    <div class="rejilla dos">
      <section class="tarjeta">
        <h3>Embudo por etapa</h3>
        <div v-for="[k, n] in embudo" :key="k" class="barra-h">
          <span>{{ NOMBRES[k] }}</span>
          <i :style="{ width: (n / maximo) * 100 + '%', background: `var(--e-${k})` }" />
          <b>{{ n }}</b>
        </div>
      </section>
      <section class="tarjeta">
        <h3>Requieren atención</h3>
        <p v-if="!estancados.length" class="tenue">Todo al día: nadie lleva más de {{ DIAS_SIN_AVANCE }} días sin avanzar.</p>
        <div v-else class="tabla-caja">
          <table class="tabla">
            <tbody>
              <tr v-for="c in estancados.slice(0, 6)" :key="c.id">
                <td>{{ c.nombre }}</td>
                <td>{{ NOMBRES[c.estado] }}</td>
                <td>{{ c.dias }} días</td>
              </tr>
            </tbody>
          </table>
        </div>
        <button v-if="estancados.length" class="btn" @click="emit('ir', 'tablero')">Ir al tablero</button>
      </section>
    </div>

    <section v-if="puede('aud')" class="tarjeta" style="margin-top: 16px">
      <h3>Últimos movimientos</h3>
      <p v-if="!movimientos.length" class="tenue">Sin movimientos todavía.</p>
      <div v-else class="tabla-caja">
        <table class="tabla">
          <tbody>
            <tr v-for="m in movimientos" :key="m.id">
              <td>{{ fecha(m.fecha) }}</td>
              <td>{{ m.usuario }}</td>
              <td>{{ m.accion }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
  </template>
</template>

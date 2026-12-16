<script setup>
import { ref } from "vue";
import { api, guardarToken, store } from "../store";
import { marca } from "../marca";

const emit = defineEmits(["entrar", "candidato", "registro"]);
const usuario = ref("");
const clave = ref("");
const error = ref("");
const cargando = ref(false);

async function enviar() {
  error.value = "";
  cargando.value = true;
  try {
    const id = usuario.value.trim();
    if (id.includes("@")) {
      // Un correo es una cuenta de candidato (el personal no usa @ en su usuario).
      const r = await api("/portal/login", {
        metodo: "POST",
        cuerpo: { email: id.toLowerCase(), clave: clave.value },
      });
      guardarToken("");
      sessionStorage.setItem("token_portal", r.token);
      emit("candidato");
    } else {
      const r = await api("/login", { metodo: "POST", cuerpo: { usuario: id, clave: clave.value } });
      sessionStorage.removeItem("token_portal");
      guardarToken(r.token);
      store.usuario = r.usuario;
      emit("entrar");
    }
  } catch (e) {
    error.value = e.message;
  } finally {
    cargando.value = false;
  }
}
</script>

<template>
  <div class="login">
    <section class="login-arte">
      <div class="marca"><img v-if="marca.logo" :src="marca.logo" :alt="marca.nombre" /><template v-else><span class="punto" /> {{ marca.nombre }}</template></div>
      <h1>{{ marca.lema }}</h1>
      <p>{{ marca.descripcion }}</p>
    </section>
    <section class="login-form">
      <form @submit.prevent="enviar">
        <h2>Iniciar sesión</h2>
        <label>Usuario o correo<input v-model="usuario" autocomplete="username" required autofocus /></label>
        <label>Contraseña<input v-model="clave" type="password" autocomplete="current-password" required /></label>
        <p v-if="error" class="error" role="alert">{{ error }}</p>
        <button class="btn primario" :disabled="cargando">{{ cargando ? "Entrando…" : "Entrar" }}</button>
        <button class="btn" type="button" @click="emit('registro')">¿Buscas empleo? Crear cuenta de candidato</button>
      </form>
    </section>
  </div>
</template>

import { createApp } from "vue";
import App from "./App.vue";
import Portal from "./views/Portal.vue";
import "./style.css";

// /portal es la entrada de candidatos; el resto es el sistema del personal.
const esPortal = location.pathname.startsWith("/portal");
createApp(esPortal ? Portal : App).mount("#app");

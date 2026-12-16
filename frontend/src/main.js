import { createApp } from "vue";
import App from "./App.vue";
import "./style.css";
import { marca } from "./marca";

document.title = `${marca.nombre} · Contrataciones`;

createApp(App).mount("#app");

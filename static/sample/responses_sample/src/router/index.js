
import { defineAsyncComponent } from "vue";
import { createRouter, createWebHashHistory } from "vue-router";
import { loadSfcModule } from "../loaders/sfc_loader.js";


const createSfcPage = (relativePath) =>
  defineAsyncComponent(() => loadSfcModule(relativePath));

const routes = [
  {
    path: "/",
    redirect: "/chat",
  },
  {
    path: "/chat",
    name: "chat",
    component: createSfcPage("../pages/chat_page.vue"),
  },
  {
    path: "/settings",
    name: "settings",
    component: createSfcPage("../pages/settings_page.vue"),
  },
  {
    path: "/logs",
    name: "logs",
    component: createSfcPage("../pages/logs_page.vue"),
  },
  {
    path: "/theme",
    name: "theme",
    component: createSfcPage("../pages/theme_page.vue"),
  },
];

export const router = createRouter({
  history: createWebHashHistory(),
  routes,
});

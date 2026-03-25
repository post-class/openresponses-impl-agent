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
    path: "/agents/:threadId/:agentId?",
    name: "agent-detail",
    component: createSfcPage("../pages/agent_detail_page.vue"),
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

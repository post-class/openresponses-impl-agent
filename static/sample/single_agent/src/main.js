
import * as Vue from "vue";
import { createPinia } from "pinia";
import { loadSfcModule } from "./loaders/sfc_loader.js";
import { router } from "./router/index.js";
import { LocalStorageService } from "./services/local_storage_service.js";
import { ConfigService } from "./services/config_service.js";
import { useAppStore } from "./stores/app_store.js";
import { SettingsModel } from "./models/settings.js";
import { ChatService } from "./services/chat_service.js";
import { FileService } from "./services/file_service.js";
import { ToolsService } from "./services/tools_service.js";
import { ThemeService } from "./services/theme_service.js";

window.Vue = Vue;
window.AppGlobals = window.AppGlobals || {};
window.AppGlobals.useAppStore = useAppStore;
window.AppGlobals.loadSfcModule = loadSfcModule;
window.AppGlobals.ConfigService = ConfigService;
window.AppGlobals.SettingsModel = SettingsModel;
window.AppGlobals.ChatService = ChatService;
window.AppGlobals.FileService = FileService;
window.AppGlobals.ToolsService = ToolsService;
window.AppGlobals.ThemeService = ThemeService;

const appComponent = await loadSfcModule("../app.vue");
const app = Vue.createApp(appComponent);
const pinia = createPinia();

app.use(pinia);

const store = useAppStore(pinia);
store.initialize(LocalStorageService.load());
store.fetch_available_tools();

window.AppGlobals.store = store;
window.AppGlobals.router = router;

const [
  ChatHeader,
  ChatTabNav,
  BaseButton,
  BaseInput,
  ThemeSelector,
  ThreadListItem,
  MessageItem,
  MessageInput,
  ThreadFilesPanel,
  ErrorToast,
  LoadingOverlay,
] = await Promise.all([
  loadSfcModule("../components/common/chat_header.vue"),
  loadSfcModule("../components/navigation/chat_tab_nav.vue"),
  loadSfcModule("../components/common/base_button.vue"),
  loadSfcModule("../components/common/base_input.vue"),
  loadSfcModule("../components/common/theme_selector.vue"),
  loadSfcModule("../components/chat/thread_list_item.vue"),
  loadSfcModule("../components/chat/message_item.vue"),
  loadSfcModule("../components/chat/message_input.vue"),
  loadSfcModule("../components/chat/thread_files_panel.vue"),
  loadSfcModule("../components/common/error_toast.vue"),
  loadSfcModule("../components/common/loading_overlay.vue"),
]);

app.component("chat-header", ChatHeader);
app.component("chat-tab-nav", ChatTabNav);
app.component("base-button", BaseButton);
app.component("base-input", BaseInput);
app.component("theme-selector", ThemeSelector);
app.component("thread-list-item", ThreadListItem);
app.component("message-item", MessageItem);
app.component("message-input", MessageInput);
app.component("thread-files-panel", ThreadFilesPanel);
app.component("error-toast", ErrorToast);
app.component("loading-overlay", LoadingOverlay);

app.use(router);
app.mount("#app");

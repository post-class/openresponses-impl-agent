<template>
  <div class="files-panel">
    <div class="panel-sub-head">
      <h3>thread files</h3>
      <div class="files-actions">
        <input
          ref="fileInputRef"
          class="files-upload-input"
          type="file"
          multiple
          :disabled="isBusy || !threadId"
          @change="onFileChange"
        />
        <base-button
          variant="ghost"
          :disabled="isBusy || !threadId"
          @click="openFilePicker"
        >
          Upload
        </base-button>
        <base-button
          variant="ghost"
          :disabled="isBusy || !threadId"
          @click="loadFiles"
        >
          Refresh
        </base-button>
      </div>
    </div>

    <p v-if="errorMessage" class="field-note field-note-error">{{ errorMessage }}</p>

    <div v-if="!threadId" class="empty-state compact">
      <strong>Not selected</strong>
      <span>Select a thread to display Files.</span>
    </div>
    <div v-else-if="isBusy && files.length === 0" class="empty-state compact">
      <strong>Loading</strong>
      <span>Getting a list of thread files.</span>
    </div>
    <div v-else-if="files.length === 0" class="empty-state compact">
      <strong>File not found.</strong>
      <span>Upload Please add the file from.</span>
    </div>
    <div v-else class="file-list">
      <article
        v-for="file in files"
        :key="file.relative_path || file.filename"
        class="file-item"
      >
        <div class="file-meta">
          <strong>{{ file.filename }}</strong>
          <span>{{ formatRelativePath(file) }}</span>
          <span>{{ formatFileMeta(file) }}</span>
        </div>
        <div class="files-actions">
          <base-button
            variant="ghost"
            :disabled="isBusy"
            @click="downloadFile(file)"
          >
            Download
          </base-button>
          <base-button
            variant="ghost"
            :disabled="isBusy"
            @click="deleteFile(file)"
          >
            Delete
          </base-button>
        </div>
      </article>
    </div>
  </div>
</template>

<script>
const Vue = window.Vue || {};
const ref = Vue.ref;
const watch = Vue.watch;

module.exports = {
  props: {
    threadId: {
      type: String,
      default: "",
    },
    apiBaseUrl: {
      type: String,
      default: "",
    },
  },
  setup(props) {
    const globals = window.AppGlobals || {};
    const FileService = globals.FileService;
    const files = ref ? ref([]) : { value: [] };
    const isBusy = ref ? ref(false) : { value: false };
    const errorMessage = ref ? ref("") : { value: "" };
    const fileInputRef = ref ? ref(null) : { value: null };

    const loadFiles = async () => {
      if (!props.threadId) {
        files.value = [];
        errorMessage.value = "";
        return;
      }
      isBusy.value = true;
      errorMessage.value = "";
      try {
        const payload = await FileService.fetchThreadFiles(props.apiBaseUrl, props.threadId);
        files.value =
          payload && Array.isArray(payload.files) ? payload.files : [];
      } catch (error) {
        errorMessage.value = error instanceof Error ? error.message : String(error);
      } finally {
        isBusy.value = false;
      }
    };

    if (watch) {
      watch(
        () => `${props.threadId}|${props.apiBaseUrl}`,
        () => {
          loadFiles();
        },
        { immediate: true }
      );
    }

    const openFilePicker = () => {
      if (fileInputRef.value) {
        fileInputRef.value.click();
      }
    };

    const onFileChange = async (event) => {
      const selectedFiles = Array.from(event.target.files || []);
      event.target.value = "";
      if (!props.threadId || selectedFiles.length === 0) {
        return;
      }

      isBusy.value = true;
      errorMessage.value = "";
      try {
        const payload = await FileService.uploadThreadFiles(
          props.apiBaseUrl,
          props.threadId,
          selectedFiles
        );
        files.value =
          payload && Array.isArray(payload.files) ? payload.files : [];
      } catch (error) {
        errorMessage.value = error instanceof Error ? error.message : String(error);
      } finally {
        isBusy.value = false;
      }
    };

    const resolveRelativePath = (file) => {
      if (!file || typeof file !== "object") {
        return "";
      }
      if (typeof file.relative_path === "string" && file.relative_path) {
        return file.relative_path;
      }
      return typeof file.filename === "string" ? file.filename : "";
    };

    const deleteFile = async (file) => {
      const relativePath = resolveRelativePath(file);
      if (!props.threadId || !relativePath) {
        return;
      }
      isBusy.value = true;
      errorMessage.value = "";
      try {
        await FileService.deleteThreadFile(props.apiBaseUrl, props.threadId, relativePath);
        await loadFiles();
      } catch (error) {
        errorMessage.value = error instanceof Error ? error.message : String(error);
      } finally {
        isBusy.value = false;
      }
    };

    const downloadFile = (file) => {
      const relativePath = resolveRelativePath(file);
      const filename =
        file && typeof file.filename === "string" && file.filename
          ? file.filename
          : relativePath.split("/").pop() || "";
      if (!props.threadId || !relativePath) {
        return;
      }
      const href = FileService.buildThreadFileDownloadUrl(
        props.apiBaseUrl,
        props.threadId,
        relativePath
      );
      const link = document.createElement("a");
      link.href = href;
      link.download = filename;
      document.body.appendChild(link);
      link.click();
      document.body.removeChild(link);
    };

    const formatFileMeta = (file) => {
      const size = file && typeof file.size_bytes === "number" ? file.size_bytes : 0;
      const updatedAt = file && typeof file.updated_at === "string" ? file.updated_at : "";
      const sizeLabel =
        size < 1024
          ? `${size} B`
          : size < 1024 * 1024
            ? `${(size / 1024).toFixed(1)} KB`
            : `${(size / (1024 * 1024)).toFixed(1)} MB`;
      const date = updatedAt ? new Date(updatedAt) : null;
      const updatedLabel =
        date && !Number.isNaN(date.getTime()) ? date.toLocaleString() : "-";
      return `${sizeLabel} ・ ${updatedLabel}`;
    };

    const formatRelativePath = (file) => {
      const relativePath = resolveRelativePath(file);
      return relativePath || "-";
    };

    return {
      files,
      isBusy,
      errorMessage,
      fileInputRef,
      loadFiles,
      openFilePicker,
      onFileChange,
      deleteFile,
      downloadFile,
      formatFileMeta,
      formatRelativePath,
    };
  },
};
</script>

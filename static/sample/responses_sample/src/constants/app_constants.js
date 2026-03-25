


const detectBasePath = () => {
  const pathname = window.location.pathname;
  const match = pathname.match(/^(.*?)\/sample\//);
  return match && match[1] ? match[1] : '';
};

const BASE_PATH = detectBasePath();


export const AppConstants = Object.freeze({
  storageKey: "responses_sample_app_state_v1",
  apiBaseUrl: `${BASE_PATH}/api`,
  agentInvokeEndpoint: `${BASE_PATH}/api/responses`,
  configEndpoint: `${BASE_PATH}/api/info/config`,
  availableToolsEndpoint: `${BASE_PATH}/api/info/available-tools`,
});

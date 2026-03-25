
const styleMap = new Map();


export const addStyle = (styleText, { id } = {}) => {
  const styleId = id || `sfc-style-${styleMap.size}`;
  let styleEl = styleMap.get(styleId);

  if (!styleEl) {
    styleEl = document.createElement("style");
    styleEl.setAttribute("data-sfc", styleId);
    document.head.append(styleEl);
    styleMap.set(styleId, styleEl);
  }

  styleEl.textContent = styleText;
};

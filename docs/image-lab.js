(() => {
  const core = window.ImageLabCore;
  const $ = id => document.getElementById(id);
  const state = {
    profile: {E: 0.4, A: 0.6, ES: 0.2, O: 0.5, extremity: 0.2, acquiescence: 0.1},
    ratings: [1, 2, 3, 4, 5, 3, 2, 4, 5, 1, 2, 3, 4, 5, 3, 2, 4, 5, 1, 2],
    items: [], seed: 0, nuisance: 0, mapping: "congruent", overrides: {}, ready: false,
  };
  const overrideNames = ["count", "roundness", "points", "irregularity", "gloss", "fur", "brightness", "saturation", "variety", "warmth", "size", "merging", "background"];
  const cards = new Map();
  let sourceItems = [], renderVersion = 0, initialized = false;

  function create(tag, className, text) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    if (text !== undefined) element.textContent = text;
    return element;
  }

  function slider(label, min, max, step, value, oninput) {
    const wrapper = create("label", "lab-slider");
    const caption = create("span", "lab-slider-label", label);
    const output = create("output", "lab-slider-value", Number(value).toFixed(2));
    caption.appendChild(output);
    const input = create("input");
    input.type = "range";input.min = min;input.max = max;input.step = step;input.value = value;
    input.setAttribute("aria-label", label);
    input.addEventListener("input", () => {output.value = Number(input.value).toFixed(2);oninput(Number(input.value));});
    wrapper.append(caption, input);
    return {wrapper, input, output};
  }

  function buildProfileControls() {
    const root = $("lab-profile-controls");
    root.innerHTML = "";
    for (const key of core.DIMS) {
      const control = slider(core.NAMES[key], -1, 1, 0.05, state.profile[key], value => {
        state.profile[key] = value;
        $("lab-preset").value = "custom";
        schedule();
      });
      control.input.dataset.dimension = key;
      root.appendChild(control.wrapper);
    }
  }

  function buildRatingControls() {
    const root = $("lab-ratings");
    root.innerHTML = "";
    state.ratings.forEach((rating, index) => {
      const label = create("label", "lab-rating");
      const text = create("span", "lab-rating-number", String(index + 1));
      const input = create("input");
      input.type = "number";input.min = 1;input.max = 5;input.step = 1;input.value = rating;
      input.setAttribute("aria-label", `Response ${index + 1}`);
      input.addEventListener("input", () => {
        state.ratings[index] = core.clamp(Math.round(Number(input.value) || 3), 1, 5);
        schedule();
      });
      label.append(text, input);
      root.appendChild(label);
    });
    updateItemLabels();
  }

  function updateItemLabels() {
    const history = $("lab-history").value;
    state.items = sourceItems.filter(item => history === "EA" ? ["Extraversion", "Agreeableness"].includes(item.domain) : ["Emotional Stability", "Openness"].includes(item.domain));
    document.querySelectorAll(".lab-rating").forEach((label, index) => {
      label.title = state.items[index] ? state.items[index].text_en : `Item ${index + 1}`;
    });
  }

  function buildOverrides() {
    const root = $("lab-overrides");
    root.innerHTML = "";
    for (const name of overrideNames) {
      state.overrides[name] = {enabled: false, value: 0.5};
      const row = create("div", "lab-override");
      const auto = create("label", "lab-auto");
      const checkbox = create("input");
      checkbox.type = "checkbox";checkbox.checked = true;
      checkbox.setAttribute("aria-label", `${name}: automatic`);
      auto.append(checkbox, document.createTextNode(" Auto"));
      const control = slider(name, 0, 1, 0.05, 0.5, value => {
        state.overrides[name].value = value;
        schedule();
      });
      control.input.disabled = true;
      control.input.id = `lab-override-${name}`;
      checkbox.addEventListener("change", () => {
        state.overrides[name].enabled = !checkbox.checked;
        control.input.disabled = checkbox.checked;
        schedule();
      });
      row.append(auto, control.wrapper);
      root.appendChild(row);
    }
  }

  function buildCards() {
    const root = $("lab-gallery");
    root.innerHTML = "";
    const filter = $("lab-method-filter");
    for (const method of core.METHODS) {
      const option = create("option", "", method.title);
      option.value = method.id;
      filter.appendChild(option);
    }
    for (const method of core.METHODS) {
      const card = create("section", "lab-image-card");
      card.dataset.method = method.id;
      const title = create("h3", "lab-image-title", method.title);
      const canvas = create("canvas", "lab-canvas");
      canvas.width = 384;canvas.height = 384;
      canvas.setAttribute("role", "img");
      canvas.setAttribute("aria-label", method.title);
      const link = create("a", "lab-download", "Download PNG");
      link.download = `${method.id}.png`;
      card.append(title, canvas, link);
      root.appendChild(card);
      cards.set(method.id, {card, canvas, link, rendered: false});
    }
  }

  function refreshProfileControls() {
    document.querySelectorAll("#lab-profile-controls input").forEach(input => {
      const key = input.dataset.dimension;
      input.value = state.profile[key];
      input.dispatchEvent(new Event("input", {bubbles: true}));
    });
    document.querySelectorAll("#lab-ratings input").forEach((input, index) => {input.value = state.ratings[index];});
  }

  function applyPreset(name) {
    const profiles = {
      default: {E: 0.4, A: 0.6, ES: 0.2, O: 0.5, extremity: 0.2, acquiescence: 0.1},
      average: {E: 0, A: 0, ES: 0, O: 0, extremity: 0, acquiescence: 0},
      outgoing: {E: 0.9, A: 0.7, ES: 0.5, O: 0.7, extremity: 0.1, acquiescence: 0.3},
      reserved: {E: -0.7, A: 0.5, ES: 0.7, O: -0.3, extremity: -0.2, acquiescence: -0.2},
      spiky: {E: -0.2, A: -0.9, ES: -0.9, O: -0.2, extremity: 0.5, acquiescence: 0},
      colourful: {E: 0.9, A: 0.2, ES: 0.3, O: 0.9, extremity: 0.3, acquiescence: 0.3},
    };
    if (name === "from-ratings") state.profile = core.profileFromRatings(state.items, state.ratings);
    else if (profiles[name]) state.profile = {...profiles[name]};
    if (name === "average") for (const key of overrideNames) {
      state.overrides[key].enabled = false;
      const checkbox = document.querySelector(`#lab-overrides input[type=checkbox][aria-label="${key}: automatic"]`);
      if (checkbox) {checkbox.checked = true;checkbox.dispatchEvent(new Event("change", {bubbles: true}));}
    }
    if (name === "colourful") {
      for (const key of ["saturation", "variety"]) {
        state.overrides[key] = {enabled: true, value: 0.85};
        const checkbox = document.querySelector(`#lab-overrides input[type=checkbox][aria-label="${key}: automatic"]`);
        if (checkbox) {checkbox.checked = false;checkbox.dispatchEvent(new Event("change", {bubbles: true}));}
        const input = $(`lab-override-${key}`);input.value = 0.85;input.dispatchEvent(new Event("input", {bubbles: true}));
      }
    }
    $("lab-preset").value = name === "from-ratings" ? "custom" : name;
    refreshProfileControls();
    schedule();
  }

  function applyCommand() {
    const text = $("lab-command").value.toLowerCase().trim();
    if (!text) return;
    const messages = [];
    const set = (key, value, label) => {state.profile[key] = value;messages.push(label);};
    const visual = (key, value, label) => {
      state.overrides[key] = {enabled: true, value};
      const checkbox = document.querySelector(`#lab-overrides input[type=checkbox][aria-label="${key}: automatic"]`);
      if (checkbox) {checkbox.checked = false;checkbox.dispatchEvent(new Event("change", {bubbles: true}));}
      const input = $(`lab-override-${key}`);input.value = value;input.dispatchEvent(new Event("input", {bubbles: true}));
      messages.push(label);
    };
    const highLow = (pattern, key, high, low, label) => {
      if (new RegExp(pattern).test(text)) set(key, 0.85, `${label} → high`);
      if (low && new RegExp(low).test(text)) set(key, -0.85, `${label} → low`);
    };
    if (/\baverage\b|\breset\b/.test(text)) {applyPreset("average");messages.push("reset to average");}
    highLow(/high extraversion|high e\b|more extraverted|more outgoing/, "E", null, null, "E");
    if (/low extraversion|low e\b|less extraverted|more reserved/.test(text)) set("E", -0.85, "E → low");
    highLow(/high agreeableness|high a\b|more agreeable/, "A", null, null, "A");
    if (/low agreeableness|low a\b|less agreeable/.test(text)) set("A", -0.85, "A → low");
    highLow(/high emotional stability|high es\b|more emotionally stable|less anxious/, "ES", null, null, "ES");
    if (/low emotional stability|low es\b|less emotionally stable|more anxious/.test(text)) set("ES", -0.85, "ES → low");
    highLow(/high openness|high o\b|more open/, "O", null, null, "O");
    if (/low openness|low o\b|less open/.test(text)) set("O", -0.85, "O → low");
    if (/more extreme|more extreme answers|higher extremity/.test(text)) set("extremity", 0.85, "extremity → high");
    if (/fewer extreme|less extreme|lower extremity/.test(text)) set("extremity", -0.85, "extremity → low");
    if (/more agreement|higher acquiescence|higher agreement bias/.test(text)) set("acquiescence", 0.85, "acquiescence → high");
    if (/less agreement|lower acquiescence|lower agreement bias/.test(text)) set("acquiescence", -0.85, "acquiescence → low");
    if (/gloss|shiny/.test(text)) visual("gloss", 0.9, "gloss → 0.90");
    if (/matte|not glossy/.test(text)) visual("gloss", 0.1, "gloss → 0.10");
    if (/fur|furry|hairy/.test(text)) visual("fur", 0.9, "fur → 0.90");
    if (/hairless|no fur/.test(text)) visual("fur", 0, "fur → 0");
    if (/more objects|more shapes|increase count/.test(text)) visual("count", 0.85, "count → high");
    if (/fewer objects|fewer shapes|decrease count/.test(text)) visual("count", 0.15, "count → low");
    if (/round|smooth shape/.test(text)) visual("roundness", 0.9, "roundness → 0.90");
    if (/spiky|angular/.test(text)) visual("roundness", 0.1, "roundness → 0.10");
    if (/more points|more symmetry/.test(text)) visual("points", 0.9, "points → high");
    if (/fewer points|less symmetry/.test(text)) visual("points", 0.1, "points → low");
    if (/more irregular|more jagged|more ragged/.test(text)) visual("irregularity", 0.9, "irregularity → 0.90");
    if (/less irregular|smoother|less ragged/.test(text)) visual("irregularity", 0.1, "irregularity → 0.10");
    if (/brighter|more brightness/.test(text)) visual("brightness", 0.85, "brightness → 0.85");
    if (/darker|less brightness/.test(text)) visual("brightness", 0.15, "brightness → 0.15");
    if (/more colour|more color|more saturation|colourful|colorful/.test(text)) {
      visual("saturation", 0.85, "saturation → 0.85");visual("variety", 0.85, "variety → 0.85");
    }
    if (/muted|less colour|less color|desaturate/.test(text)) {
      visual("saturation", 0.2, "saturation → 0.20");visual("variety", 0.2, "variety → 0.20");
    }
    if (/warmer|warm colour|warm color/.test(text)) visual("warmth", 0.85, "warmth → 0.85");
    if (/cooler|cool colour|cool color/.test(text)) visual("warmth", 0.15, "warmth → 0.15");
    if (/bigger|larger|increase size/.test(text)) visual("size", 0.85, "size → 0.85");
    if (/smaller|decrease size/.test(text)) visual("size", 0.15, "size → 0.15");
    if (/more merging|more blend|metaball/.test(text)) visual("merging", 0.9, "merging → 0.90");
    if (/less merging|separate objects/.test(text)) visual("merging", 0.05, "merging → 0.05");
    if (/light background|bright background/.test(text)) visual("background", 0.85, "background → 0.85");
    if (/dark background/.test(text)) visual("background", 0.15, "background → 0.15");
    const seed = text.match(/seed\s*[:=]?\s*(\d+)/);
    if (seed) {state.seed = Number(seed[1]);$("lab-seed").value = state.seed;messages.push(`seed = ${state.seed}`);}
    const nuisance = text.match(/nuisance\s*[:=]?\s*(0(?:\.\d+)?|1(?:\.0+)?)/);
    if (nuisance) {state.nuisance = Number(nuisance[1]);$("lab-nuisance").value = state.nuisance;messages.push(`nuisance = ${state.nuisance}`);}
    if (/anti-congruent|anti mapping|reversed mapping|reverse mapping/.test(text)) {state.mapping = "anti";$("lab-mapping").value = "anti";messages.push("mapping = anti");}
    if (/congruent mapping/.test(text)) {state.mapping = "congruent";$("lab-mapping").value = "congruent";messages.push("mapping = congruent");}
    $("lab-command-status").textContent = messages.length ? `Applied: ${messages.join("; ")}.` : "No supported phrase found. Try “high E, low A, more gloss, fewer objects, seed 7”.";
    refreshProfileControls();
    schedule();
  }

  function schedule(afterComplete) {
    if (!state.ready) return;
    const version = ++renderVersion;
    const selected = $("lab-method-filter").value;
    const methods = selected === "all" ? core.METHODS : core.METHODS.filter(method => method.id === selected);
    methods.forEach(method => {const entry = cards.get(method.id);entry.card.classList.remove("hidden");});
    if (selected !== "all") {
      for (const method of core.METHODS) if (method.id !== selected) cards.get(method.id).card.classList.add("hidden");
    } else {
      for (const method of core.METHODS) cards.get(method.id).card.classList.remove("hidden");
    }
    let completed = 0;
    const run = () => {
      if (version !== renderVersion || completed >= methods.length) return;
      const method = methods[completed], entry = cards.get(method.id);
      try {
        core.render(method.id, entry.canvas, state);
        entry.link.href = entry.canvas.toDataURL("image/png");
        entry.rendered = true;
        entry.card.classList.remove("lab-render-error");
      } catch (error) {
        entry.card.classList.add("lab-render-error");
        const ctx = entry.canvas.getContext("2d");
        ctx.fillStyle = "#fff";ctx.fillRect(0, 0, 384, 384);
        ctx.fillStyle = "#a33";ctx.font = "14px sans-serif";ctx.fillText(error.message, 16, 30, 350);
        console.error(method.id, error);
      }
      completed++;
      $("lab-status").textContent = `Rendering ${completed}/${methods.length} renderers…`;
      if (completed < methods.length) setTimeout(run, 0);
      else {
        $("lab-status").textContent = `${methods.length} renderer${methods.length === 1 ? "" : "s"} updated. ${core.METHODS.length} available in total.`;
        if (afterComplete) afterComplete();
      }
    };
    setTimeout(run, 0);
  }

  function downloadSettings() {
    const settings = {
      implementation: "Browser Canvas reimplementation of the procedural encoders; not a byte-for-byte reproduction of the Python research renders",
      profile: state.profile, ratings: state.ratings,
      history: $("lab-history").value, items: state.items,
      seed: state.seed, nuisance: state.nuisance, mapping: state.mapping,
      overrides: state.overrides, methods: core.METHODS.map(method => method.id),
      note: "L4 variants are diagnostic and were not admitted to the registered research comparison. These images are not personality diagnoses.",
    };
    const url = URL.createObjectURL(new Blob([JSON.stringify(settings, null, 2)], {type: "application/json"}));
    const link = document.createElement("a");link.href = url;link.download = "image-lab-settings.json";link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  function downloadAtlas() {
    $("lab-method-filter").value = "all";
    schedule();
    schedule(() => {
      const columns = 4, cellW = 400, cellH = 430, header = 70;
      const atlas = document.createElement("canvas");
      atlas.width = columns * cellW;atlas.height = header + Math.ceil(core.METHODS.length / columns) * cellH;
      const ctx = atlas.getContext("2d");
      ctx.fillStyle = "#fff";ctx.fillRect(0, 0, atlas.width, atlas.height);
      ctx.fillStyle = "#17202a";ctx.font = "bold 22px sans-serif";ctx.fillText("Procedural image atlas", 20, 30);
      ctx.font = "13px sans-serif";ctx.fillText("Browser reimplementation. L4 variants are diagnostic, not admitted research channels. Not a personality diagnosis.", 20, 54);
      core.METHODS.forEach((method, index) => {
        const entry = cards.get(method.id), x = (index % columns) * cellW, y = header + Math.floor(index / columns) * cellH;
        ctx.fillStyle = "#17202a";ctx.font = "bold 14px sans-serif";ctx.fillText(method.title, x + 10, y + 22);
        ctx.drawImage(entry.canvas, x + 8, y + 32, 384, 384);
        ctx.strokeStyle = "#dbe2ea";ctx.strokeRect(x + 8, y + 32, 384, 384);
      });
      const link = document.createElement("a");link.href = atlas.toDataURL("image/png");link.download = "image-lab-atlas.png";link.click();
    });
  }

  function initialize() {
    if (initialized) return;
    initialized = true;
    buildProfileControls();buildRatingControls();buildOverrides();buildCards();
    state.ready = true;
    refreshProfileControls();
    $("lab-preset").value = "default";
    fetch("data/ipip50_items.json").then(response => {
      if (!response.ok) throw new Error("Item metadata unavailable");
      return response.json();
    }).then(data => {sourceItems = data.items;updateItemLabels();schedule();}).catch(error => {
      $("lab-status").textContent = `Item metadata unavailable; numeric rendering remains available. ${error.message}`;
    });
  }

  function bind() {
    $("lab-preset").addEventListener("change", event => applyPreset(event.target.value));
    $("lab-seed").addEventListener("input", event => {state.seed = Math.max(0, Math.round(Number(event.target.value) || 0));schedule();});
    $("lab-nuisance").addEventListener("input", event => {state.nuisance = Number(event.target.value);$("lab-nuisance-value").value = state.nuisance.toFixed(2);schedule();});
    $("lab-mapping").addEventListener("change", event => {state.mapping = event.target.value;schedule();});
    $("lab-history").addEventListener("change", () => {updateItemLabels();schedule();});
    $("lab-method-filter").addEventListener("change", schedule);
    $("lab-apply-command").addEventListener("click", applyCommand);
    $("lab-command").addEventListener("keydown", event => {if (event.key === "Enter") applyCommand();});
    $("lab-download-settings").addEventListener("click", downloadSettings);
    $("lab-download-atlas").addEventListener("click", downloadAtlas);
    $("lab-derive").addEventListener("click", () => applyPreset("from-ratings"));
    $("tab-results").addEventListener("click", () => {
      $("results-view").classList.remove("hidden");$("lab-view").classList.add("hidden");
      $("tab-results").classList.add("active");$("tab-lab").classList.remove("active");
    });
    $("tab-lab").addEventListener("click", () => {
      initialize();
      $("results-view").classList.add("hidden");$("lab-view").classList.remove("hidden");
      $("tab-results").classList.remove("active");$("tab-lab").classList.add("active");
      schedule();
    });
    if (new URLSearchParams(window.location.search).get("lab") === "1") $("tab-lab").click();
  }

  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", bind);
  else bind();
})();

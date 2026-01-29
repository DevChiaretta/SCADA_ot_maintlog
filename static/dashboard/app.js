const REFRESH_MS = 5000;

const els = {
  connDot: document.getElementById("connDot"),
  connText: document.getElementById("connText"),
  plantSelect: document.getElementById("plantSelect"),
  sevSelect: document.getElementById("sevSelect"),

  kpiAlarms: document.getElementById("kpiAlarms"),
  kpiAlarmsHint: document.getElementById("kpiAlarmsHint"),
  kpiWos: document.getElementById("kpiWos"),
  kpiWosHint: document.getElementById("kpiWosHint"),
  kpiUpdated: document.getElementById("kpiUpdated"),

  alarmsTable: document.querySelector("#alarmsTable tbody"),
  wosTable: document.querySelector("#wosTable tbody"),
  alarmsTag: document.getElementById("alarmsTag"),
  wosTag: document.getElementById("wosTag"),
};

function fmtTime(iso){
  if(!iso) return "—";
  try {
    const d = new Date(iso);
    return d.toLocaleString("it-IT", { hour:"2-digit", minute:"2-digit", second:"2-digit", day:"2-digit", month:"2-digit" });
  } catch { return "—"; }
}

function safe(v, fallback="—"){
  if(v === null || v === undefined || v === "") return fallback;
  return String(v);
}

async function fetchJson(url){
  const r = await fetch(url, { headers: { "Accept": "application/json" }});
  if(!r.ok) throw new Error(`HTTP ${r.status}`);
  return await r.json();
}

/**
 * Adatta qui i nomi endpoint se nel tuo router sono diversi.
 * Tipico DRF router: /api/plants/ /api/alarm-events/ /api/workorders/
 */
const API = {
  plants: "/api/plants/",
  alarms: "/api/alarm-events/?page_size=8",
  wos: "/api/workorders/?page_size=8",
};

function setConn(ok){
  if(ok){
    els.connDot.style.background = "var(--ok)";
    els.connDot.style.boxShadow = "0 0 0 4px rgba(46,229,157,.16)";
    els.connText.textContent = "API OK";
  } else {
    els.connDot.style.background = "var(--alarm)";
    els.connDot.style.boxShadow = "0 0 0 4px rgba(255,92,119,.16)";
    els.connText.textContent = "API KO";
  }
}

function normalizeList(data){
  // DRF può rispondere {results:[...]} oppure [...]
  if(Array.isArray(data)) return data;
  if(data && Array.isArray(data.results)) return data.results;
  return [];
}

function badgeSev(sev){
  const s = (sev || "").toUpperCase();
  if(s.includes("TRIP")) return { cls:"trip blink", label:"TRIP" };
  if(s.includes("ALARM")) return { cls:"alarm blink", label:"ALARM" };
  if(s.includes("WARN")) return { cls:"warn", label:"WARN" };
  return { cls:"info", label: s || "INFO" };
}

function badgeWoStatus(st){
  const s = (st || "").toUpperCase();
  if(s.includes("DONE") || s.includes("CLOSED")) return { cls:"done", label:"DONE" };
  if(s.includes("OPEN")) return { cls:"alarm", label:"OPEN" };
  if(s.includes("INPROG") || s.includes("WIP")) return { cls:"warn", label:"WIP" };
  return { cls:"info", label: s || "OPEN" };
}

function getPlantCode(x){
  // supporta: x.plant (obj), x.plant_code, x.plantId…
  return (
    x?.plant?.code ||
    x?.plant?.name ||
    x?.plant_code ||
    x?.plantName ||
    x?.plant ||
    "—"
  );
}
function getAssetCode(x){
  return (
    x?.asset?.code ||
    x?.asset?.name ||
    x?.asset_code ||
    x?.assetName ||
    x?.asset ||
    "—"
  );
}

function applyFilters(list, type){
  const plant = els.plantSelect.value;
  const sev = els.sevSelect.value;

  return list.filter(x => {
    if(plant){
      const p = getPlantCode(x);
      if(String(p) !== plant) return false;
    }
    if(type === "alarms" && sev){
      const s = (x?.severity || x?.sev || x?.level || "").toUpperCase();
      if(!s.includes(sev)) return false;
    }
    return true;
  });
}

function renderAlarms(list){
  els.alarmsTable.innerHTML = "";
  if(!list.length){
    els.alarmsTable.innerHTML = `<tr class="skeleton"><td colspan="4">Nessun allarme (o DB vuoto).</td></tr>`;
    els.alarmsTag.textContent = "0 items";
    return;
  }

  els.alarmsTag.textContent = `${list.length} items`;
  for(const a of list){
    const sevRaw = a?.severity ?? a?.sev ?? a?.level ?? "ALARM";
    const b = badgeSev(sevRaw);
    const plant = getPlantCode(a);
    const asset = getAssetCode(a);
    const msg = a?.message ?? a?.text ?? a?.description ?? a?.title ?? "—";
    const ts = a?.occurred_at ?? a?.created_at ?? a?.ts ?? a?.timestamp;

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><span class="badge ${b.cls}">${b.label}</span></td>
      <td><div class="mono">${safe(plant)} / ${safe(asset)}</div></td>
      <td>${safe(msg)}</td>
      <td class="right mono">${fmtTime(ts)}</td>
    `;
    els.alarmsTable.appendChild(tr);
  }
}

function renderWos(list){
  els.wosTable.innerHTML = "";
  if(!list.length){
    els.wosTable.innerHTML = `<tr class="skeleton"><td colspan="4">Nessun work order (o DB vuoto).</td></tr>`;
    els.wosTag.textContent = "0 items";
    return;
  }

  els.wosTag.textContent = `${list.length} items`;
  for(const w of list){
    const stRaw = w?.status ?? w?.state ?? "OPEN";
    const b = badgeWoStatus(stRaw);
    const plant = getPlantCode(w);
    const asset = getAssetCode(w);
    const title = w?.title ?? w?.summary ?? w?.description ?? "—";
    const ts = w?.created_at ?? w?.opened_at ?? w?.ts ?? w?.timestamp;

    const tr = document.createElement("tr");
    tr.innerHTML = `
      <td><span class="badge ${b.cls}">${b.label}</span></td>
      <td><div class="mono">${safe(plant)} / ${safe(asset)}</div></td>
      <td>${safe(title)}</td>
      <td class="right mono">${fmtTime(ts)}</td>
    `;
    els.wosTable.appendChild(tr);
  }
}

function updateKpis(alarms, wos){
  const activeAlarms = alarms.length;
  const openWos = wos.length;

  els.kpiAlarms.textContent = String(activeAlarms);
  els.kpiWos.textContent = String(openWos);

  // hint “smart” (giusto per vibe)
  els.kpiAlarmsHint.textContent = activeAlarms ? "attenzione: verificare priorità" : "ok: nessuna anomalia";
  els.kpiWosHint.textContent = openWos ? "interventi pianificati" : "nessun intervento aperto";

  els.kpiUpdated.textContent = new Date().toLocaleString("it-IT", { hour:"2-digit", minute:"2-digit", second:"2-digit" });
}

async function loadPlants(){
  try{
    const data = normalizeList(await fetchJson(API.plants));
    // popola select con code o name
    const seen = new Set();
    for(const p of data){
      const code = p?.code || p?.name;
      if(!code || seen.has(code)) continue;
      seen.add(code);
      const opt = document.createElement("option");
      opt.value = code;
      opt.textContent = code;
      els.plantSelect.appendChild(opt);
    }
  }catch{
    // se non esiste endpoint plants, pace: la dashboard vive lo stesso
  }
}

async function refresh(){
  try{
    const alarmsRaw = normalizeList(await fetchJson(API.alarms));
    const wosRaw = normalizeList(await fetchJson(API.wos));

    setConn(true);

    const alarms = applyFilters(alarmsRaw, "alarms");
    const wos = applyFilters(wosRaw, "wos");

    renderAlarms(alarms);
    renderWos(wos);
    updateKpis(alarms, wos);

  }catch(err){
    setConn(false);
    els.alarmsTable.innerHTML = `<tr class="skeleton"><td colspan="4">Errore API: ${safe(err.message)}</td></tr>`;
    els.wosTable.innerHTML = `<tr class="skeleton"><td colspan="4">Errore API: ${safe(err.message)}</td></tr>`;
  }
}

els.plantSelect?.addEventListener("change", refresh);
els.sevSelect?.addEventListener("change", refresh);

(async function init(){
  await loadPlants();
  await refresh();
  setInterval(refresh, REFRESH_MS);
})();

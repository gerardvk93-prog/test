const state = {
  token: localStorage.getItem("token") || "",
  user: null,
};

const $ = (id) => document.getElementById(id);

function toIso(localValue) {
  return new Date(localValue).toISOString();
}

async function request(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (state.token) headers.Authorization = `Bearer ${state.token}`;

  const res = await fetch(path, { ...options, headers });
  const payload = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(payload.error || "Onbekende fout");
  return payload;
}

function setRolePanels(role) {
  $("planner-panel").classList.toggle("hidden", role !== "planner");
  $("admin-panel").classList.toggle("hidden", role !== "administratie");
  $("employee-panel").classList.toggle("hidden", role !== "medewerker");
}

async function refreshData() {
  try {
    const [planning, registrations] = await Promise.all([request("/planning-items"), request("/registrations")]);
    $("planning-list").textContent = JSON.stringify(planning.items, null, 2);
    $("registration-list").textContent = JSON.stringify(registrations.items, null, 2);
  } catch (err) {
    $("planning-list").textContent = err.message;
  }
}

async function bootstrapAfterLogin() {
  const me = await request("/me");
  state.user = me.user;
  $("whoami").textContent = `${state.user.naam} (${state.user.rol})`;
  $("login-card").classList.add("hidden");
  $("app-shell").classList.remove("hidden");
  setRolePanels(state.user.rol);
  await refreshData();
}

$("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("login-error").textContent = "";
  const data = new FormData(event.target);
  try {
    const response = await request("/auth/login", {
      method: "POST",
      headers: {},
      body: JSON.stringify({
        email: data.get("email"),
        password: data.get("password"),
      }),
    });
    state.token = response.token;
    localStorage.setItem("token", response.token);
    await bootstrapAfterLogin();
  } catch (err) {
    $("login-error").textContent = err.message;
  }
});

$("logout").addEventListener("click", () => {
  localStorage.removeItem("token");
  location.reload();
});

$("planning-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(event.target);
  await request("/planning-items", {
    method: "POST",
    body: JSON.stringify({
      medewerker_id: Number(data.get("medewerker_id")),
      project_id: Number(data.get("project_id")),
      starttijd: toIso(data.get("starttijd")),
      eindtijd: toIso(data.get("eindtijd")),
      item_type: data.get("item_type"),
    }),
  });
  event.target.reset();
  await refreshData();
});

$("planner-status-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(event.target);
  await request("/registration-status", {
    method: "POST",
    body: JSON.stringify({
      urenregistratie_id: Number(data.get("urenregistratie_id")),
      status: data.get("status"),
    }),
  });
  await refreshData();
});

$("admin-status-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(event.target);
  await request("/registration-status", {
    method: "POST",
    body: JSON.stringify({
      urenregistratie_id: Number(data.get("urenregistratie_id")),
      status: "Afgehandeld",
    }),
  });
  await refreshData();
});

$("hours-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(event.target);
  await request("/hour-rules", {
    method: "POST",
    body: JSON.stringify({
      urenregistratie_id: Number(data.get("urenregistratie_id")),
      handeling: data.get("handeling"),
      starttijd: toIso(data.get("starttijd")),
      eindtijd: toIso(data.get("eindtijd")),
      pauze_minuten: Number(data.get("pauze_minuten") || 0),
      op_zaak: data.get("op_zaak") === "on",
    }),
  });
  event.target.reset();
  await refreshData();
});

if (state.token) {
  bootstrapAfterLogin().catch(() => {
    localStorage.removeItem("token");
    state.token = "";
  });
}

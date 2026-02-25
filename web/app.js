const state = { token: localStorage.getItem("token"), user: null };

const loginCard = document.getElementById("login-card");
const app = document.getElementById("app");
const loginError = document.getElementById("login-error");
const welcome = document.getElementById("welcome");

const plannerView = document.getElementById("planner-view");
const adminView = document.getElementById("admin-view");
const employeeView = document.getElementById("employee-view");

function toIso(value) {
  return new Date(value).toISOString();
}

async function api(path, options = {}) {
  const headers = { "Content-Type": "application/json", ...(options.headers || {}) };
  if (state.token) headers.Authorization = `Bearer ${state.token}`;
  const response = await fetch(path, { ...options, headers });
  const data = await response.json();
  if (!response.ok) throw new Error(data.error || "Onbekende fout");
  return data;
}

function showView(role) {
  plannerView.classList.toggle("hidden", role !== "planner");
  adminView.classList.toggle("hidden", role !== "administratie");
  employeeView.classList.toggle("hidden", role !== "medewerker");
}

async function refreshData() {
  try {
    const [planning, registrations] = await Promise.all([
      api("/planning-items"),
      api("/registrations"),
    ]);
    document.getElementById("planning-output").textContent = JSON.stringify(planning.items, null, 2);
    document.getElementById("registrations-output").textContent = JSON.stringify(registrations.items, null, 2);
  } catch (err) {
    document.getElementById("planning-output").textContent = err.message;
  }
}

async function bootstrap() {
  if (!state.token) return;
  try {
    const me = await api("/me");
    state.user = me.user;
    loginCard.classList.add("hidden");
    app.classList.remove("hidden");
    welcome.textContent = `Welkom ${state.user.naam} (${state.user.rol})`;
    showView(state.user.rol);
    await refreshData();
  } catch {
    localStorage.removeItem("token");
    state.token = null;
  }
}

// Login
document.getElementById("login-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  loginError.textContent = "";
  const form = new FormData(event.target);
  try {
    const data = await api("/auth/login", {
      method: "POST",
      headers: {},
      body: JSON.stringify({
        email: form.get("email"),
        password: form.get("password"),
      }),
    });
    state.token = data.token;
    localStorage.setItem("token", state.token);
    await bootstrap();
  } catch (err) {
    loginError.textContent = err.message;
  }
});

document.getElementById("logout").addEventListener("click", () => {
  localStorage.removeItem("token");
  location.reload();
});

// Planner forms
document.getElementById("planning-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(event.target);
  await api("/planning-items", {
    method: "POST",
    body: JSON.stringify({
      medewerker_id: Number(form.get("medewerker_id")),
      project_id: Number(form.get("project_id")),
      starttijd: toIso(form.get("starttijd")),
      eindtijd: toIso(form.get("eindtijd")),
      item_type: form.get("item_type"),
      notitie: form.get("notitie") || "",
    }),
  });
  event.target.reset();
  await refreshData();
});

document.getElementById("status-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(event.target);
  await api("/registration-status", {
    method: "POST",
    body: JSON.stringify({
      urenregistratie_id: Number(form.get("urenregistratie_id")),
      status: form.get("status"),
    }),
  });
  await refreshData();
});

// Admin form
document.getElementById("admin-status-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(event.target);
  await api("/registration-status", {
    method: "POST",
    body: JSON.stringify({
      urenregistratie_id: Number(form.get("urenregistratie_id")),
      status: "Afgehandeld",
    }),
  });
  await refreshData();
});

// Employee form
document.getElementById("hours-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  const form = new FormData(event.target);
  await api("/hour-rules", {
    method: "POST",
    body: JSON.stringify({
      urenregistratie_id: Number(form.get("urenregistratie_id")),
      handeling: form.get("handeling"),
      starttijd: toIso(form.get("starttijd")),
      eindtijd: toIso(form.get("eindtijd"),),
      pauze_minuten: Number(form.get("pauze_minuten") || 0),
      op_zaak: form.get("op_zaak") === "on",
      notitie: form.get("notitie") || "",
    }),
  });
  event.target.reset();
  await refreshData();
});

bootstrap();

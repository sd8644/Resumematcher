const BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

export const getToken = () => localStorage.getItem("token");
export const setToken = (t) =>
  t ? localStorage.setItem("token", t) : localStorage.removeItem("token");

async function request(path, { method = "GET", body, form } = {}) {
  const headers = {};
  const token = getToken();
  if (token) headers.Authorization = `Bearer ${token}`;

  let payload;
  if (form) {
    payload = form; // browser sets the multipart boundary itself
  } else if (body) {
    headers["Content-Type"] = "application/json";
    payload = JSON.stringify(body);
  }

  let res;
  try {
    res = await fetch(BASE + path, { method, headers, body: payload });
  } catch {
    throw new Error("Cannot reach the API. Is the backend running on " + BASE + "?");
  }
  if (res.status === 204) return null;

  const data = await res.json().catch(() => null);
  if (!res.ok) {
    const d = data?.detail;
    const msg =
      typeof d === "string" ? d
      : Array.isArray(d) ? d.map((e) => e.msg).join(", ")
      : `Request failed (${res.status})`;
    throw new Error(msg);
  }
  return data;
}

export const api = {
  register: (email, password, role) =>
    request("/auth/register", { method: "POST", body: { email, password, role } }),
  login: (email, password) =>
    request("/auth/login", { method: "POST", body: { email, password } }),
  me: () => request("/auth/me"),

  uploadResume: (file) => {
    const form = new FormData();
    form.append("file", file);
    return request("/resumes", { method: "POST", form });
  },
  resumes: () => request("/resumes"),
  deleteResume: (id) => request(`/resumes/${id}`, { method: "DELETE" }),
  matches: (id) => request(`/resumes/${id}/matches?top_k=8`),

  jobs: () => request("/jobs"),
  createJob: (job) => request("/jobs", { method: "POST", body: job }),
  candidates: (jobId) => request(`/jobs/${jobId}/candidates?top_k=10`),
};

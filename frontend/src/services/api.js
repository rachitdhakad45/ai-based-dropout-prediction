import axios from "axios";

// Backend base URL (change to your deployed URL when live)
const API_BASE_URL =
  import.meta.env.VITE_API_BASE_URL || (import.meta.env.DEV ? "http://127.0.0.1:8000" : window.location.origin);

const API = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// ------------------------------------------
// REQUEST INTERCEPTOR: choose the right token
// ------------------------------------------

API.interceptors.request.use(
  (config) => {
    const url = config.url || "";

    // Only /student/... routes use the student token
    const isStudentRoute = url.startsWith("/student/") || (url === "/chat" && sessionStorage.getItem("student_token"));

    const token = isStudentRoute
      ? sessionStorage.getItem("student_token")
      : sessionStorage.getItem("admin_token");

    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error)
);

// ------------------------------------------
// ADMIN AUTH & ADMIN SERVICES
// ------------------------------------------

export const loginAdmin = async (email, password) => {
  const response = await API.post("/login", { email, password });
  if (response.data.access_token) {
    sessionStorage.setItem("admin_token", response.data.access_token);
    sessionStorage.setItem("admin_profile", JSON.stringify(response.data.admin));
  }
  return response.data;
};

export const logoutAdmin = () => {
  endDemo("admin");
  sessionStorage.removeItem("admin_token");
  sessionStorage.removeItem("admin_profile");
};

export const getPendingStudents = async () =>
  (await API.get("/admin/pending-students")).data;

export const getAllStudents = async () =>
  (await API.get("/students")).data;

export const searchStudents = async (query) =>
  (await API.get("/students/search", { params: { q: query } })).data;

export const createStudentRecord = async (studentData) =>
  (await API.post("/students", studentData)).data;

export const updateStudentApproval = async (studentId, status) =>
  (await API.patch(`/admin/students/${studentId}/approval`, { status })).data;

// ------------------------------------------
// STUDENT SERVICES
// ------------------------------------------

export const registerStudentAccount = async (studentData) => {
  const response = await API.post("/student/register", studentData);
  return response.data;
};

export const loginStudent = async (email, password) => {
  const response = await API.post("/student/login", { email, password });
  if (response.data.access_token) {
    sessionStorage.setItem("student_token", response.data.access_token);
    sessionStorage.setItem("student_profile", JSON.stringify(response.data.student));
  }
  return response.data;
};

export const logoutStudent = () => {
  endDemo("student");
  sessionStorage.removeItem("student_token");
  sessionStorage.removeItem("student_profile");
};

export const getStudentProfile = async () => {
  const response = await API.get("/student/me");
  return response.data;
};

export const getMyAssessments = async () => {
  const response = await API.get("/student/my-assessments");
  return response.data;
};

// ------------------------------------------
// DASHBOARD & PREDICTION SERVICES
// ------------------------------------------

export const getDashboardStats = async () => (await API.get("/dashboard-stats")).data;

export const predictStudent = async (studentData) =>
  (await API.post("/predict", { student_data: studentData })).data;

export const getCounselling = async (studentData) =>
  (await API.post("/counsel", { student_data: studentData })).data;

export const sendChatMessage = async (message) =>
  (await API.post("/chat", { message })).data;

export const getExplainSamples = async () => {
  return (await API.get("/explain/samples")).data;
};

export const getShapExplanation = async (studentData) =>
  (await API.post("/explain", { student_data: studentData })).data;

export const startDemo = async (role) => {
  const { data } = await axios.post(API_BASE_URL + "/demo/start/" + role);
  sessionStorage.setItem(role + "_token", data.access_token);
  sessionStorage.setItem(role + "_profile", JSON.stringify(data[role]));
  return data[role];
};

function endDemo(role) {
  const token = sessionStorage.getItem(role + "_token");
  if (token && JSON.parse(sessionStorage.getItem(role + "_profile"))?.demo) {
    axios.post(API_BASE_URL + "/demo/end", {}, {
      headers: { Authorization: "Bearer " + token },
    }).catch(() => {}); // Server also expires abandoned sessions.
  }
}

API.interceptors.response.use(response => response, error => {
  if (error.response?.status === 401) {
    for (const role of ["admin", "student"]) {
      const token = sessionStorage.getItem(role + "_token");
      if (token && error.config.headers.Authorization === "Bearer " + token &&
          JSON.parse(sessionStorage.getItem(role + "_profile"))?.demo) {
        sessionStorage.removeItem(role + "_token");
        sessionStorage.removeItem(role + "_profile");
        window.location.reload();
      }
    }
  }
  return Promise.reject(error);
});

export default API;
export const assessStudent = async (id, student_data) =>
  (await API.post(`/admin/students/${id}/assess`, { student_data })).data;

import axios from "axios";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";
const api = axios.create({ baseURL: `${API_URL}/api` });

export const getClassifications = () => api.get("/classifications/");
export const createClassification = (data) => api.post("/classifications/", data);
export const updateClassification = (id, data) => api.put(`/classifications/${id}`, data);
export const deleteClassification = (id) => api.delete(`/classifications/${id}`);

export const ingestDocuments = (classificationId, files) => {
  const form = new FormData();
  form.append("classification_id", classificationId);
  files.forEach((f) => form.append("files", f));
  return api.post("/training/ingest", form, { headers: { "Content-Type": "multipart/form-data" } });
};
export const getTrainingDocuments = () => api.get("/training/documents");
export const deleteTrainingDocument = (id) => api.delete(`/training/documents/${id}`);

export const classifyDocument = (file) => {
  const form = new FormData();
  form.append("file", file);
  return api.post("/inference/classify", form, { headers: { "Content-Type": "multipart/form-data" } });
};
export const getInferenceResults = () => api.get("/inference/results");

import apiClient from "../api/apiClient";

export async function getBicycles() {
  const response = await apiClient.get("/bicycles");
  return response.data;
}

export async function getBicycleById(id) {
  const response = await apiClient.get(`/bicycles/${id}`);
  return response.data;
}

export async function createBicycle(payload) {
  const response = await apiClient.post("/bicycles", payload);
  return response.data;
}

import apiClient from "../api/apiClient";

export async function updateQuantity(partId, quantity) {
  const response = await apiClient.put(`/parts/${partId}/quantity`, { quantity });
  return response.data;
}

export async function moveNextStage(partId) {
  const response = await apiClient.put(`/parts/${partId}/next-stage`);
  return response.data;
}

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request(path, options = {}) {
  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...options.headers,
    },
  });

  if (!response.ok) {
    const error = await response.json().catch(() => ({
      error_code: "REQUEST_FAILED",
      message: "Request failed",
    }));
    throw new Error(error.message);
  }

  if (response.status === 204) return null;
  return response.json();
}

export const customerApi = {
  list: () => request("/api/v1/customer/products"),
  purchase: (id) => request(`/api/v1/customer/products/${id}/purchase`, { method: "POST" }),
};

export const adminApi = {
  list: (token) =>
    request("/api/v1/admin/products", {
      headers: { Authorization: `Bearer ${token}` },
    }),
  create: (token, product) =>
    request("/api/v1/admin/products", {
      method: "POST",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify(product),
    }),
  update: (token, id, product) =>
    request(`/api/v1/admin/products/${id}`, {
      method: "PATCH",
      headers: { Authorization: `Bearer ${token}` },
      body: JSON.stringify(product),
    }),
  remove: (token, id) =>
    request(`/api/v1/admin/products/${id}`, {
      method: "DELETE",
      headers: { Authorization: `Bearer ${token}` },
    }),
};

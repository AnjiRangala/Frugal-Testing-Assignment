async function requestJson(url, options = {}) {
  const response = await fetch(url, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  const payload = await response.json();
  if (!response.ok) {
    throw new Error(payload.error || `Request failed with status ${response.status}`);
  }
  return payload;
}

export const Inventory = Object.freeze({
  add(productId, size) {
    return requestJson("/api/cart", {
      method: "POST",
      body: JSON.stringify({ product_id: productId, size }),
    });
  },
  updateQuantity(productId, size, quantity) {
    return requestJson("/api/cart/quantity", {
      method: "PUT",
      body: JSON.stringify({ product_id: productId, size, quantity }),
    });
  },
  loadCart() {
    return requestJson("/api/cart");
  },
});
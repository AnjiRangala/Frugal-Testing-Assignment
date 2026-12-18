import { Inventory } from "./inventory.js";

const root = document.querySelector("#cart-root");
const list = document.querySelector("#cart-items");
const status = document.querySelector("#cart-status");
const errorBoundary = document.querySelector("#cart-error");
const totalLabel = document.querySelector("#cart-total");
const canvas = document.querySelector("#cart-summary-canvas");
const checkout = document.querySelector(".checkout-button");
let cartState = { items: [], total: 0 };

function validateCart(payload) {
  const problems = [];
  if (!payload || !Array.isArray(payload.items) || typeof payload.total !== "number") {
    throw new Error("response must contain items and a numeric total");
  }
  payload.items.forEach((item, index) => {
    if (!Number.isInteger(item.quantity) || item.quantity < 1) {
      problems.push(`items[${index}].quantity must be a positive integer`);
    }
    if (typeof item.unit_price !== "number" || !Number.isFinite(item.unit_price) || item.unit_price < 0) {
      problems.push(`items[${index}].unit_price must be a non-negative number`);
    }
  });
  if (problems.length) throw new Error(problems.join("; "));
  return payload;
}

function formatPrice(value) {
  return new Intl.NumberFormat("en-US", { style: "currency", currency: "USD" }).format(value);
}

function createCartItem(item) {
  const row = document.createElement("li");
  row.className = "cart-item";
  row.dataset.productId = item.product_id;
  row.dataset.size = item.size;
  row.dataset.quantity = String(item.quantity);

  const thumb = document.createElement("div");
  thumb.className = `cart-thumb visual-${item.product_id}`;
  thumb.setAttribute("aria-hidden", "true");
  const art = document.createElement("span");
  art.className = `product-art ${item.product_id === "trail-runner" ? "art-runner" : item.product_id === "field-jacket" ? "art-jacket" : "art-pack"}`;
  thumb.append(art);

  const copy = document.createElement("div");
  copy.className = "cart-item-copy";
  const title = document.createElement("h2");
  title.textContent = item.name;
  const details = document.createElement("p");
  details.textContent = `SIZE ${item.size} · QTY `;
  const quantityButton = document.createElement("button");
  quantityButton.className = "quantity-button";
  quantityButton.type = "button";
  quantityButton.textContent = "+";
  quantityButton.setAttribute("aria-label", `Increase quantity of ${item.name}`);
  quantityButton.dataset.quantityIncrement = "true";
  const quantityValue = document.createElement("span");
  quantityValue.className = "quantity-value";
  quantityValue.dataset.cartQuantity = "true";
  quantityValue.textContent = String(item.quantity);
  details.append(quantityButton, quantityValue);
  copy.append(title, details);

  const price = document.createElement("span");
  price.className = "item-price";
  price.dataset.cartPrice = "true";
  price.textContent = formatPrice(item.unit_price * item.quantity);
  quantityButton.addEventListener("click", () => changeQuantity(item, item.quantity + 1));
  row.append(thumb, copy, price);
  return row;
}

function drawSummary(state) {
  const context = canvas.getContext("2d");
  if (!context) return;
  const width = canvas.width;
  context.clearRect(0, 0, width, canvas.height);
  context.fillStyle = "#fbfbf6";
  context.fillRect(0, 0, width, canvas.height);
  context.fillStyle = "#748078";
  context.font = "12px monospace";
  context.fillText("FIELDWORK / YOUR CART", 20, 33);
  context.strokeStyle = "#d7dcd5";
  context.beginPath();
  context.moveTo(20, 49);
  context.lineTo(width - 20, 49);
  context.stroke();
  context.fillStyle = "#202b26";
  context.font = "15px sans-serif";
  context.fillText(`${state.items.length} line item${state.items.length === 1 ? "" : "s"}`, 20, 84);
  context.font = "12px monospace";
  context.fillStyle = "#748078";
  context.fillText("ESTIMATED TOTAL", 20, 128);
  context.fillStyle = "#244b3e";
  context.font = "bold 25px sans-serif";
  context.fillText(formatPrice(state.total), 20, 170);
  canvas.setAttribute("aria-label", `Cart summary: ${state.items.length} line items, total ${formatPrice(state.total)}`);
}

function render(state) {
  list.replaceChildren(...state.items.map(createCartItem));
  totalLabel.textContent = formatPrice(state.total);
  checkout.disabled = state.items.length === 0;
  status.textContent = state.items.length ? `${state.items.length} item line${state.items.length === 1 ? "" : "s"}` : "Your cart is empty.";
  if (!state.items.length) {
    const empty = document.createElement("li");
    empty.className = "cart-empty";
    empty.textContent = "There is nothing in your cart yet.";
    list.append(empty);
  }
  drawSummary(state);
}

async function changeQuantity(item, quantity) {
  const previousState = structuredClone(cartState);
  errorBoundary.hidden = true;
  try {
    const payload = await Inventory.updateQuantity(item.product_id, item.size, quantity);
    cartState = validateCart(payload);
    render(cartState);
  } catch (error) {
    cartState = previousState;
    render(cartState);
    errorBoundary.textContent = `Cart update rejected: ${error.message}. Previous cart state was kept.`;
    errorBoundary.hidden = false;
    window.__lastCartValidationErrors = error.message;
    console.error("Cart response schema rejected; previous state retained:", error.message);
  }
}

async function loadCart() {
  root.setAttribute("aria-busy", "true");
  try {
    cartState = validateCart(await Inventory.loadCart());
    render(cartState);
  } catch (error) {
    errorBoundary.textContent = `Cart could not be loaded: ${error.message}`;
    errorBoundary.hidden = false;
    console.error("Cart loading failed:", error.message);
  } finally {
    root.setAttribute("aria-busy", "false");
  }
}

loadCart();
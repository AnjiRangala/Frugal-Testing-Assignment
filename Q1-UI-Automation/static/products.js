import { Inventory } from "./inventory.js";

const grid = document.querySelector("#product-grid");
const status = document.querySelector("#product-status");
const artClass = {
  "trail-runner": "art-runner",
  "field-jacket": "art-jacket",
  "studio-pack": "art-pack",
};

function renderProduct(product) {
  const card = document.createElement("article");
  card.className = "product-card";
  card.dataset.productId = product.id;

  const visual = document.createElement("div");
  visual.className = `product-visual visual-${product.id}`;
  visual.setAttribute("role", "img");
  visual.setAttribute("aria-label", `${product.name} local product illustration`);
  const art = document.createElement("span");
  art.className = `product-art ${artClass[product.id] || ""}`;
  visual.append(art);

  const info = document.createElement("div");
  info.className = "product-info";
  const heading = document.createElement("div");
  heading.className = "product-heading";
  const name = document.createElement("h2");
  name.textContent = product.name;
  const price = document.createElement("span");
  price.className = "product-price";
  price.textContent = `$${product.price.toFixed(2)}`;
  heading.append(name, price);

  const category = document.createElement("p");
  category.className = "product-category";
  category.textContent = product.category;
  const actions = document.createElement("div");
  actions.className = "product-actions";
  const size = document.createElement("select");
  size.className = "size-select";
  size.classList.add("size-selector");
  size.setAttribute("aria-label", `Size for ${product.name}`);
  size.dataset.productSize = product.id;
  for (const optionValue of product.sizes) {
    const option = document.createElement("option");
    option.value = optionValue;
    option.textContent = optionValue;
    size.append(option);
  }

  const addButton = document.createElement("button");
  addButton.className = "add-button";
  addButton.type = "button";
  addButton.dataset.addToCart = product.id;
  addButton.innerHTML = "Add to cart <span aria-hidden=\"true\">+</span>";
  addButton.addEventListener("click", async () => {
    addButton.disabled = true;
    try {
      await Inventory.add(product.id, size.value);
      status.textContent = `${product.name}, size ${size.value}, added to your cart.`;
    } catch (error) {
      status.textContent = `Unable to add item: ${error.message}`;
    } finally {
      addButton.disabled = false;
    }
  });
  actions.append(size, addButton);
  info.append(heading, category, actions);
  card.append(visual, info);
  return card;
}

async function loadProducts() {
  grid.setAttribute("aria-busy", "true");
  try {
    const response = await fetch("/api/products");
    if (!response.ok) throw new Error(`Product API returned ${response.status}`);
    const payload = await response.json();
    if (!Array.isArray(payload.products)) throw new Error("Product response schema is invalid");
    const cards = payload.products.map(renderProduct);
    grid.replaceChildren(...cards);
  } catch (error) {
    grid.replaceChildren();
    status.textContent = `Products could not be loaded: ${error.message}`;
    console.error("Product loading failed:", error.message);
  } finally {
    grid.dataset.loaded = "true";
    grid.setAttribute("aria-busy", "false");
  }
}

loadProducts();
/* Tekron Gaming storefront — vanilla JS, no dependencies.
   Cart is local; digital checkout opens secure Payhip pages.
   Affiliate deal links should be replaced in catalog.json once approved. */
const state = { items: [], filter: "All", query: "", cart: [] };

const $ = (sel) => document.querySelector(sel);
const money = (n) => "$" + Number(n).toFixed(2);

async function init() {
  try {
    const res = await fetch("catalog.json", { cache: "no-store" });
    const data = await res.json();
    state.items = data.items || [];
  } catch (err) {
    console.error("Catalog load failed", err);
    state.items = [];
  }
  loadCart();
  wireEvents();
  render();
}

function wireEvents() {
  document.querySelectorAll("[data-filter]").forEach((btn) => {
    btn.addEventListener("click", () => {
      state.filter = btn.dataset.filter;
      document.querySelectorAll(".nav-link").forEach((n) =>
        n.classList.toggle("active", n.dataset.filter === state.filter)
      );
      render();
      $("#top").scrollIntoView({ behavior: "smooth" });
    });
  });

  $("#search").addEventListener("input", (e) => {
    state.query = e.target.value.trim().toLowerCase();
    render();
  });

  $("#cartBtn").addEventListener("click", () => toggleCart(true));
  $("#closeCart").addEventListener("click", () => toggleCart(false));
  $("#overlay").addEventListener("click", () => toggleCart(false));
  $("#checkout").addEventListener("click", checkout);

  $("#grid").addEventListener("click", (e) => {
    const add = e.target.closest("[data-add]");
    if (add) {
      const item = state.items.find((i) => i.id === add.dataset.add);
      if (item) addToCart(item);
    }
  });
}

function filtered() {
  return state.items.filter((i) => {
    const inCat = state.filter === "All" || i.category === state.filter;
    const inQuery =
      !state.query ||
      (i.title + " " + i.brand + " " + i.desc + " " + i.platform)
        .toLowerCase()
        .includes(state.query);
    return inCat && inQuery;
  });
}

function render() {
  const grid = $("#grid");
  const list = filtered();
  $("#sectionTitle").textContent =
    state.filter === "All" ? "All Products" : state.filter;
  $("#resultCount").textContent = list.length + " item" + (list.length === 1 ? "" : "s");
  $("#empty").hidden = list.length !== 0;

  grid.innerHTML = list
    .map(
      (i) => `
    <article class="card">
      <div class="card-art">
        <div class="accent" style="background:linear-gradient(135deg, ${i.accent}, transparent)"></div>
        <span class="badge">${escapeHtml(i.badge || "")}</span>
      </div>
      <div class="card-body">
        <span class="card-brand">${escapeHtml(i.brand || "")}</span>
        <h3 class="card-title">${escapeHtml(i.title)}</h3>
        <p class="card-desc">${escapeHtml(i.desc || "")}</p>
        <div class="card-meta">
          <span class="price">${i.price === 0 ? "FREE" : money(i.price)}</span>
          <span class="platform">${escapeHtml(i.platform || "")}</span>
        </div>
        <div class="card-actions">
          ${
            i.type === "digital"
              ? `<button class="btn add-btn" data-add="${i.id}">Add to cart</button>
                 <a class="btn btn-primary" href="${escapeAttr(i.url)}" target="_blank" rel="noopener">Buy</a>`
              : `<a class="btn btn-primary" href="${escapeAttr(i.url)}" target="_blank" rel="noopener">View deal</a>`
          }
        </div>
      </div>
    </article>`
    )
    .join("");
}

/* Cart */
function loadCart() {
  try {
    state.cart = JSON.parse(localStorage.getItem("tekron_cart") || "[]");
  } catch {
    state.cart = [];
  }
  updateCartUI();
}

function saveCart() {
  localStorage.setItem("tekron_cart", JSON.stringify(state.cart));
  updateCartUI();
}

function addToCart(item) {
  if (!state.cart.find((c) => c.id === item.id)) {
    state.cart.push({ id: item.id, title: item.title, price: item.price, url: item.url });
    saveCart();
  }
  toggleCart(true);
}

function removeFromCart(id) {
  state.cart = state.cart.filter((c) => c.id !== id);
  saveCart();
}

function updateCartUI() {
  $("#cartCount").textContent = state.cart.length;
  const box = $("#cartItems");
  if (!state.cart.length) {
    box.innerHTML = '<p class="muted">Your cart is empty.</p>';
  } else {
    box.innerHTML = state.cart
      .map(
        (c) => `
      <div class="cart-row">
        <span>${escapeHtml(c.title)}<br><span class="muted small">${money(c.price)}</span></span>
        <button class="rm" data-rm="${c.id}" aria-label="Remove">✕</button>
      </div>`
      )
      .join("");
    box.querySelectorAll("[data-rm]").forEach((b) =>
      b.addEventListener("click", () => removeFromCart(b.dataset.rm))
    );
  }
  const total = state.cart.reduce((s, c) => s + Number(c.price || 0), 0);
  $("#cartTotal").textContent = money(total);
}

function toggleCart(open) {
  $("#cart").classList.toggle("open", open);
  $("#cart").setAttribute("aria-hidden", String(!open));
  $("#overlay").hidden = !open;
}

function checkout() {
  if (!state.cart.length) return;
  // Each digital item completes on its own secure Payhip checkout page.
  state.cart.forEach((c) => window.open(c.url, "_blank", "noopener"));
  alert("Opening secure Payhip checkout for each item. Payhip handles payment and delivery.");
}

function escapeHtml(str) {
  return String(str)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}
function escapeAttr(str) {
  return escapeHtml(str).replaceAll("'", "&#39;");
}

init();

(() => {
  const testMode = new URLSearchParams(window.location.search).get("testMode") === "1";
  const closedRoots = new WeakMap();
  const randomId = () => crypto.randomUUID();

  class PaymentGateway extends HTMLElement {
    constructor() {
      super();
      const root = this.attachShadow({ mode: "open" });
      const toggleId = `remember-${randomId()}`;
      root.innerHTML = `
        <style>
          :host { display:block; }
          .gateway { display:grid; grid-template-columns:minmax(0,1.2fr) minmax(270px,.8fr); gap:18px; }
          .panel { border:1px solid #cbd6d1; background:#fff; }
          .panel-head { display:flex; align-items:center; justify-content:space-between; padding:17px 20px; border-bottom:1px solid #dfe6e2; }
          .panel-head strong { font:600 12px "Trebuchet MS",sans-serif; }
          .panel-head span { color:#647672; font:9px Consolas,monospace; }
          .ledger-frame { display:block; width:100%; min-height:270px; border:0; background:#f9fbfa; }
          .settings { padding:18px 20px; }
          .settings h2 { margin:0 0 16px; font:500 19px Georgia,serif; }
          .setting-row { display:flex; justify-content:space-between; align-items:center; gap:14px; padding:13px 0; border-top:1px solid #e4e9e6; }
          .setting-copy { display:grid; gap:5px; }
          .setting-copy strong { font:600 11px "Trebuchet MS",sans-serif; }
          .setting-copy span { color:#647672; font:10px Consolas,monospace; }
          .switch { appearance:none; width:42px; height:24px; flex:none; position:relative; border:0; border-radius:15px; background:#bdc9c4; cursor:pointer; }
          .switch::after { content:""; position:absolute; width:18px; height:18px; top:3px; left:3px; border-radius:50%; background:#fff; transition:transform .15s ease; }
          .switch[aria-checked="true"] { background:#17594b; }
          .switch[aria-checked="true"]::after { transform:translateX(18px); }
          .switch:focus-visible { outline:3px solid #bb644c; outline-offset:3px; }
          .live-status { margin:16px 0 0; min-height:35px; padding:10px; color:#17594b; background:#e9f4ef; font:10px Consolas,monospace; }
          @media (max-width:700px) { .gateway { grid-template-columns:1fr; } .ledger-frame { min-height:245px; } }
        </style>
        <section class="gateway" aria-label="Payment gateway">
          <div class="panel">
            <div class="panel-head"><strong>Authorization ledger</strong><span>SECURE FRAME / SAME ORIGIN</span></div>
            <iframe class="ledger-frame" title="Authorization ledger" src="./iframe.html"></iframe>
          </div>
          <aside class="panel settings" aria-label="Authorization preferences">
            <h2>Review preferences</h2>
            <div class="setting-row">
              <div class="setting-copy"><strong>Remember this device</strong><span>Applies to this demo only</span></div>
              <button id="${toggleId}" class="switch" type="button" role="switch" aria-label="Remember this device" aria-checked="false" data-qa="${randomId()}"></button>
            </div>
            <p class="live-status" role="status" aria-live="polite">Authorization ready for review.</p>
          </aside>
        </section>`;

      this.id = `payment-gateway-${randomId()}`;
      this.dataset.qa = randomId();
      this.setAttribute("role", "group");
      this.setAttribute("aria-label", "Payment gateway");

      const toggle = root.querySelector('[role="switch"]');
      const liveStatus = root.querySelector('[aria-live="polite"]');
      toggle.addEventListener("click", () => {
        const checked = toggle.getAttribute("aria-checked") === "true";
        toggle.setAttribute("aria-checked", String(!checked));
        liveStatus.textContent = !checked ? "Device preference enabled." : "Device preference disabled.";
      });

      const frame = root.querySelector("iframe");
      frame.id = `ledger-frame-${randomId()}`;
      frame.dataset.qa = randomId();
    }
  }

  class MainApplication extends HTMLElement {
    constructor() {
      super();
      const root = this.attachShadow({ mode: "closed" });
      closedRoots.set(this, root);
      root.innerHTML = `
        <style>
          :host { display:block; }
          .application { border:1px solid #b8c9c1; padding:17px; background:#e1ebe6; }
          .app-bar { min-height:28px; display:flex; align-items:center; justify-content:space-between; gap:12px; padding:0 3px 14px; }
          .app-bar strong { color:#17594b; font:10px Consolas,monospace; }
          .app-bar span { color:#647672; font:9px Consolas,monospace; }
        </style>
        <section class="application" role="region" aria-label="Ledger authorization application">
          <div class="app-bar"><strong>MAIN APPLICATION / COMPONENT BOUNDARY</strong><span>LOCAL SESSION</span></div>
          <payment-gateway></payment-gateway>
        </section>`;
      this.id = `main-application-${randomId()}`;
      this.dataset.qa = randomId();
    }
  }

  if (!customElements.get("payment-gateway")) customElements.define("payment-gateway", PaymentGateway);
  if (!customElements.get("main-application")) customElements.define("main-application", MainApplication);

  if (testMode) {
    Object.defineProperty(window, "__shadowTestInterface", {
      configurable: false,
      enumerable: false,
      writable: false,
      value: Object.freeze({
        getClosedRoot(host) {
          if (!(host instanceof MainApplication)) throw new TypeError("Only the owned main-application host is authorized");
          const root = closedRoots.get(host);
          if (!root) throw new Error("Closed root has not been initialized for this host");
          return root;
        },
      }),
    });
  }
})();
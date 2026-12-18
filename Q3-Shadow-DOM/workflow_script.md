# Workflow Recording Narration

**Introduction**<br>
“This is my Frugal Testing Software Associate assessment project: Sealed Closed-Boundary Shadow DOM Pathfinding and Accessibility Tree Refactoring. It is a synthetic local HTML demonstration, not a payment application.”

**Show the component boundaries**<br>
“The page contains a `main-application` custom element with a closed Shadow Root. Inside it, `payment-gateway` owns an open Shadow Root. That root contains a same-origin iframe with the Authorize Ledger button. In normal mode, `main-application.shadowRoot` is null, and ordinary document selectors cannot cross that closed boundary.”

**Explain authorized test access**<br>
“Because this demonstration owns the component, it retains the closed-root reference in a WeakMap. The narrow `__shadowTestInterface` is installed only with the explicit `testMode=1` query parameter. It is not available in normal mode. This is a test seam for this owned fixture, not a way for standard JavaScript to pierce an arbitrary closed root.”

**Run the semantic locator**<br>
“The raw JavaScript locator starts at the document, traverses the authorized closed root, then recursively visits open roots and same-origin iframe documents. It identifies the target by the stable accessible role and name, not generated IDs, classes, positions, or XPath. The locator returns diagnostic details and rejects ambiguous matches.”

**Validate dynamic attributes and accessibility**<br>
“I refresh the app multiple times. IDs and `data-qa` UUIDs change, while the button remains role `button` and name `Authorize Ledger`. The test also checks the gateway switch's `aria-checked` state and its polite live-status region. A negative test adds a duplicate accessible button and confirms the locator reports ambiguity instead of guessing.”

**Review evidence**<br>
“The test run writes actual timestamped logs, JSON results, a Playwright trace, and a screenshot under `reports`. I review those artifacts to distinguish observed results from expected behavior.”
(async () => {
  const targetRole = "button";
  const targetName = "Authorize Ledger";
  const observedRoots = new WeakSet();
  const frameListeners = new WeakSet();
  let latestResult;
  let finished = false;
  let resolveResult;

  const observer = new MutationObserver(() => check());

  function observeRoot(root) {
    if (!root || observedRoots.has(root)) return;
    observedRoots.add(root);
    try {
      observer.observe(root, { subtree: true, childList: true, attributes: true, characterData: true });
    } catch (error) {
      return;
    }
  }

  function roleOf(element) {
    const explicitRole = element.getAttribute("role");
    if (explicitRole) return explicitRole.trim().split(/\s+/)[0];
    const tag = element.localName;
    if (tag === "button") return "button";
    if (tag === "a" && element.hasAttribute("href")) return "link";
    if (tag === "textarea") return "textbox";
    if (tag === "select") return element.multiple ? "listbox" : "combobox";
    if (tag === "input") {
      const type = (element.getAttribute("type") || "text").toLowerCase();
      if (type === "checkbox") return "checkbox";
      if (type === "radio") return "radio";
      if (["button", "submit", "reset", "image"].includes(type)) return "button";
      return "textbox";
    }
    return null;
  }

  function nameOf(element) {
    const ariaLabel = element.getAttribute("aria-label");
    if (ariaLabel && ariaLabel.trim()) return ariaLabel.trim();
    const labelledBy = element.getAttribute("aria-labelledby");
    if (labelledBy) {
      const labelledText = labelledBy
        .split(/\s+/)
        .map((id) => element.ownerDocument.getElementById(id)?.textContent || "")
        .join(" ")
        .replace(/\s+/g, " ")
        .trim();
      if (labelledText) return labelledText;
    }
    if (element.localName === "img") return (element.getAttribute("alt") || "").trim();
    return (element.innerText || element.textContent || "").replace(/\s+/g, " ").trim();
  }

  function scan() {
    const matches = [];
    const diagnostics = {
      rootsVisited: 0,
      framesVisited: 0,
      inaccessibleFrames: [],
      closedRoot: "not-started",
      standardHostShadowRootIsNull: null,
      errors: [],
    };
    const visited = new WeakSet();

    function visitRoot(root, path) {
      if (!root || visited.has(root)) return;
      visited.add(root);
      diagnostics.rootsVisited += 1;
      observeRoot(root);

      let elements;
      try {
        elements = root.querySelectorAll("*");
      } catch (error) {
        diagnostics.errors.push(`Cannot query ${path}: ${error.message}`);
        return;
      }

      for (const element of elements) {
        if (roleOf(element) === targetRole && nameOf(element) === targetName) {
          matches.push({
            role: targetRole,
            accessibleName: targetName,
            id: element.id || null,
            dataQa: element.getAttribute("data-qa"),
            path,
          });
        }

        if (element.shadowRoot) {
          const label = element.localName || "shadow-host";
          visitRoot(element.shadowRoot, `${path} > ${label}[open-shadow]`);
        }

        if (element.localName === "iframe") {
          if (!frameListeners.has(element)) {
            frameListeners.add(element);
            element.addEventListener("load", () => check());
          }
          try {
            const frameDocument = element.contentDocument;
            if (!frameDocument) {
              diagnostics.inaccessibleFrames.push(`${path} > iframe: document not ready`);
            } else {
              diagnostics.framesVisited += 1;
              visitRoot(frameDocument, `${path} > iframe(${element.title || "untitled"})`);
            }
          } catch (error) {
            diagnostics.inaccessibleFrames.push(`${path} > iframe: ${error.name}`);
          }
        }
      }
    }

    visitRoot(document, "document");
    const mainHost = document.querySelector("main-application");
    diagnostics.standardHostShadowRootIsNull = Boolean(mainHost && mainHost.shadowRoot === null);
    const testInterface = window.__shadowTestInterface;
    if (!mainHost) {
      diagnostics.closedRoot = "main-application host not found";
    } else if (!testInterface || typeof testInterface.getClosedRoot !== "function") {
      diagnostics.closedRoot = "inaccessible: authorized test interface is disabled";
    } else {
      try {
        const closedRoot = testInterface.getClosedRoot(mainHost);
        diagnostics.closedRoot = closedRoot ? "authorized test reference acquired" : "authorized reference missing";
        if (closedRoot) visitRoot(closedRoot, "main-application[closed-shadow via test interface]");
      } catch (error) {
        diagnostics.closedRoot = `authorized access failed: ${error.message}`;
      }
    }

    const status = matches.length === 1 ? "found" : matches.length > 1 ? "ambiguous" : "not_found";
    const message = status === "found"
      ? "Unique target found by semantic role and accessible name."
      : status === "ambiguous"
        ? `Found ${matches.length} targets with the requested role and accessible name; refusing to guess.`
        : "No matching target was found before the bounded wait expired.";
    return { status, message, target: { role: targetRole, accessibleName: targetName }, matchCount: matches.length, matches, diagnostics };
  }

  function finish(result) {
    if (finished) return;
    finished = true;
    observer.disconnect();
    window.clearTimeout(timeoutId);
    resolveResult(result);
  }

  function check() {
    if (finished) return;
    latestResult = scan();
    if (latestResult.status !== "not_found") finish(latestResult);
  }

  const promise = new Promise((resolve) => { resolveResult = resolve; });
  const timeoutId = window.setTimeout(() => {
    if (latestResult) {
      latestResult.message = "Bounded wait expired. " + latestResult.message;
      finish(latestResult);
    } else {
      finish(scan());
    }
  }, 4000);
  check();
  return promise;
})()
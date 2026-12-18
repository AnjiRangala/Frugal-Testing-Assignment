# Workflow Video Narration Script

**Introduction**<br>
“This is my Frugal Testing Software Associate assessment project, Dynamic HTML5 Canvas State Drifts and Asynchronous Race Interceptions. It is a synthetic storefront running entirely on localhost.”

**Show the storefront**<br>
“The product page is served by Flask. Product loading, inventory requests, and cart behavior are separated into their own JavaScript modules. The catalog shows local product illustrations, prices, size selectors, and add-to-cart controls. While the product API is pending, the grid reports `aria-busy=true` and displays skeleton cards.”

**Explain network interception and polling**<br>
“Playwright intercepts the product API, selects a random delay from three to six seconds using a non-blocking timer, fetches the actual local response, and fulfills the route. The log records the selected delay and measured elapsed time. The test uses MutationObserver-backed conditional polling to observe the busy, skeleton, and loaded states without fixed UI waits.”

**Demonstrate the race**<br>
“As soon as the skeleton disappears, the test clicks the first size selector. A controlled DOM replacement detaches the clicked element. The rapid second click uses that stale handle and records Playwright’s actual detached-element error. The retry logic reacquires the element and recovers within a maximum of three attempts; timestamps establish the timing.”

**Demonstrate cart validation**<br>
“After adding the selected item, the browser opens the cart and renders a canvas summary. The quantity update response is intercepted after the local API returns. The test records the original payload, changes quantity to 1.5 and unit price to an invalid string, then fulfills the corrupted JSON. Client schema validation rejects it, reports the error, and preserves the previous displayed quantity, total, and canvas.”

**Review evidence and close**<br>
“The run captures console errors, DOM mutations, before-and-after screenshots, a Playwright trace, timestamped logs, and a pytest summary. I review those artifacts to report only the observed outcome. This mock is for testing only, not for production commerce or payments.”
# Visual recipes for PokeDev HTML

## Colored cards

Give each card one purpose and pair the status color with visible text such as Confirmed, Pending, or Blocked. Use a border or accent strip for emphasis. Use two or three columns on a desktop report and place the most relevant card first. Pick only the cards that help the reader make a decision.

```html
<section class="cards" aria-label="Workflow status">
  <article class="card info"><h2>Scope</h2><p>Export payments for one bill.</p></article>
  <article class="card pending"><h2>Pending</h2><p>Confirm who can download it.</p></article>
  <article class="card done"><h2>Verified</h2><p>Empty bills export a header row.</p></article>
</section>
<style>
  .cards { display:grid; grid-template-columns:repeat(3, 1fr); gap:12px; }
  .card { border-radius:10px; padding:16px; border-left:5px solid var(--accent); background:var(--surface); color:#17253a; }
  .info { --accent:#1d4ed8; --surface:#eff6ff; }
  .pending { --accent:#b45309; --surface:#fffbeb; }
  .done { --accent:#15803d; --surface:#f0fdf4; }
  .blocked { --accent:#b91c1c; --surface:#fef2f2; }
  .transform { --accent:#6d28d9; --surface:#f5f3ff; }
</style>
```

## Charts

- For values by category, use horizontal bars sorted by size when the categories have no natural order. Use a zero baseline, units, and the exact value next to every bar.
- For change over time, use an ordered line chart with labeled axes and retain visible gaps when data is missing. State the period and unit in the caption.
- For totals and their composition over time, use stacked bars by period with a labeled legend. Show exact category counts in a companion table.
- For a before-and-after comparison, align the two views, use the same scale, and label the actual change.
- Use values from the source. Label fabricated numbers as examples. For tiny datasets, keep a short text or table equivalent beside the chart. A CSS bar with a visible value works without script.

## Flows and task dependencies

Draw the mechanism one handoff at a time. Use labels such as Validate bill, Build CSV, or Permit download instead of generic Stage 1 and Stage 2. Name decision outcomes on distinct paths. Use a separate path only when it adds a dependency, a branch, or a retry.

The workflow accepts one path per line inside a fenced `flow` block. Separate nodes with `->`. Repeat the exact node label when paths share a step. Keep blocks to 12 paths, 8 nodes per path, and 100 characters per label.

```flow
Receive export request -> Check permission -> Allowed -> Stream CSV
Check permission -> Denied -> Return 403
```

## Two-stage walkthrough

When an intermediate result is hard to picture, show a concrete input, the result of stage 1, and what stage 2 consumes or returns. Add a sample success path and a separate failure path if the intermediate result changes the outcome. A two-step interaction earns its place when the reader can see a payload or decision change. Use buttons and native HTML so keyboard navigation works.

This standalone example shows both steps without JavaScript and adds a guided walkthrough when script runs.

```html
<section id="export-walkthrough">
  <h2>Export a bill</h2>
  <div data-controls hidden>
    <label>Permission <select data-permission><option value="allowed">Allowed</option><option value="denied">Denied</option></select></label>
    <button type="button" data-next>Next</button>
    <button type="button" data-reset>Reset</button>
    <output aria-live="polite"></output>
  </div>
  <article data-step><h3>1. Check permission</h3><p>Bill 42 and an admin request produce an allow decision. A denied request ends with 403.</p></article>
  <article data-step><h3>2. Stream CSV</h3><p>An allowed request returns payments-bill-42.csv with a header and its payment rows.</p></article>
  <aside data-denial><h3>Denied · 403</h3><p>The request stops at the permission check.</p></aside>
</section>
<script>
  (() => {
    const demo = document.querySelector("#export-walkthrough");
    const steps = [...demo.querySelectorAll("[data-step]")];
    const next = demo.querySelector("[data-next]");
    const reset = demo.querySelector("[data-reset]");
    const permission = demo.querySelector("[data-permission]");
    const denial = demo.querySelector("[data-denial]");
    const output = demo.querySelector("output");
    function show(index) {
      const blocked = permission.value === "denied";
      const current = blocked ? 0 : index;
      steps.forEach((step, position) => { step.hidden = position !== current; });
      denial.hidden = !blocked;
      output.value = blocked ? "Stopped at permission check" : "Step " + (current + 1) + " of " + steps.length;
      next.disabled = blocked || current === steps.length - 1;
    }
    next.addEventListener("click", () => show(1));
    permission.addEventListener("change", () => show(0));
    reset.addEventListener("click", () => {
      permission.value = "allowed";
      show(0);
    });
    demo.querySelector("[data-controls]").hidden = false;
    show(0);
  })();
</script>
```

Keep standalone CSS and JavaScript in the delivered HTML. Put user-supplied labels in escaped markup or assign them with `textContent`. Initialize the script after the relevant markup and show how to reset each interaction.

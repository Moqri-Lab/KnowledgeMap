import { boot, showLoadError } from "./boot.js";

boot().then(run).catch(showLoadError);

function run({ model: KM }) {
  const s = KM.stats;
  const m = KM.meta, c = m.disease.codes;
  document.getElementById("build-meta").textContent = `Built ${m.built}. Anchor review: ${m.anchor.cite} (PMID ${m.anchor.pmid}). Disease codes: ${c.MONDO}, ICD10 ${c.ICD10}, OMIM ${c.OMIM}, Orphanet ${c.Orphanet}.`;
  document.querySelectorAll("[data-stat]").forEach((el) => { el.textContent = String(s[el.dataset.stat]); });
  const links = [...document.querySelectorAll(".toc a")], toc = document.querySelector(".toc");
  const set = (id) => links.forEach((a) => {
    const on = a.getAttribute("href") === "#" + id;
    a.classList.toggle("on", on);
    if (on && getComputedStyle(toc).overflowX === "auto") toc.scrollTo({ left: a.offsetLeft - 20, behavior: "smooth" });
  });
  const atEnd = () => innerHeight + scrollY >= document.documentElement.scrollHeight - 2;
  // at the end of the page, keep the section the reader just chose if it is on screen; otherwise the last one
  const endId = () => { const t = document.getElementById(location.hash.slice(1)); return t && links.some((a) => a.hash === "#" + t.id) && t.getBoundingClientRect().top >= -2 && t.getBoundingClientRect().top < innerHeight ? t.id : links[links.length - 1].hash.slice(1); };
  const io = new IntersectionObserver((es) => {
    const v = es.filter((e) => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top)[0];
    if (v && !atEnd()) set(v.target.id);
  }, { rootMargin: "-20% 0px -70% 0px" });
  links.forEach((a) => io.observe(document.querySelector(a.getAttribute("href"))));
  // the last section can be too short to reach the observer's band, so the end of the page selects it
  addEventListener("scroll", () => { if (atEnd()) set(endId()); }, { passive: true });
  set("summary");
  document.getElementById("copy-cite").onclick = (e) => {
    const button = e.target;
    const say = (text) => { button.textContent = text; setTimeout(() => (button.textContent = "Copy"), 1500); };
    if (!navigator.clipboard) return say("Not available");
    navigator.clipboard.writeText(document.getElementById("cite-text").innerText).then(() => say("Copied"), () => say("Copy failed"));
  };
}

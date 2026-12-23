/* Paste into the browser's javascript tool on an announcement / product page.
   Lists embedded videos (Vimeo/YouTube/Mux, including inside shadow roots), the page's images (press images),
   the og:image, and every heading with its page offset in CSS px (for cropping a tall shot: px = offset * 2 + ~230 in headless). */
(() => {
  const vids = [], walk = (r) => r.querySelectorAll("*").forEach((el) => {
    if (el.tagName === "IFRAME" && /vimeo|youtube|mux|wistia/.test(el.src)) vids.push(el.src);
    if (el.tagName === "VIDEO") vids.push(el.currentSrc || el.src || [...el.querySelectorAll("source")].map((s) => s.src).join(" "));
    if (el.shadowRoot) walk(el.shadowRoot); });
  walk(document);
  const imgs = [...document.querySelectorAll("img")].map((i) => i.currentSrc || i.src).filter((s) => s && !/data:|svg|avatar|icon|logo/i.test(s)).map((s) => s.split("?")[0]);
  const og = [...document.querySelectorAll('meta[property="og:image"]')].map((m) => m.content);
  const heads = [...document.querySelectorAll("h1,h2,h3,h4")].map((h) => `${Math.round(h.getBoundingClientRect().top + scrollY)}  ${h.textContent.trim().slice(0, 70)}`);
  return { videos: [...new Set(vids)], images: [...new Set(imgs)], og, headings: heads };
})()

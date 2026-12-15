/*
 * Sensitive-text rules, shared logic with ai_model/sensitive.py.
 * Each OCR line is joined into a string; every regex match marks the words it touches.
 */
(function () {
  "use strict";
  const RULES = [
    ["email", /[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\. ?[A-Za-z]{2,}/g],  // OCR sometimes reads "example. com"
    // The value must look like a secret (has a digit, dash, underscore or 8+ chars), so "PIN is" doesn't match.
    ["secret", /\b(?:pass(?:word)?|passwd|pwd|token|secret|api[_ -]?key|access[_ -]?key|pin)\b\s*[:=]?\s*(\S*[\d_=-]\S*|\S{8,})/dgi],
    ["bank", /\b[A-Z]{2}\d{2}(?: ?[A-Z0-9]{4}){3,7}(?: ?[A-Z0-9]{1,3})?\b/g],
    ["card", /\b(?:\d[ -]?){13,19}\b/g],
    ["ip", /\b(?:\d{1,3}\.){3}\d{1,3}\b/g],
    ["id", /\b(?:[0-9A-F]{2}[:-]){5}[0-9A-F]{2}\b/gi],
    ["phone", /(?:\+\d{1,3}[ .-]?)?\(?\d{2,4}\)?[ .-]?\d{3,4}[ .-]?\d{3,4}\b/g],
    ["link", /\b(?:discord\.gg|bit\.ly|t\.me|wa\.me|chat\.whatsapp\.com)\/\S+|https?:\/\/\S*[?&](?:token|key|code|session)=\S+/gi],
    ["address", /\b\d{1,5},?\s+(?:[A-Z][a-zé]+\s){1,3}(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Boulevard|Blvd|Drive|Dr|Terrace|Way|Place|Court|Ct|Square|Sq|Rue|Allée|Chemin|Impasse)\b[^|]*/g],
    ["date", /\b\d{1,2}[\/.-]\d{1,2}[\/.-](?:19|20)\d{2}\b/g],
    ["code", /(?<![:.\/\d])(?<!: )\b\d{4,8}\b(?![.:\d])/g],  // not ports (":3000") or versions
  ];
  const KEYWORD = /^(?:pass(?:word)?|passwd|pwd|pin|token|secret|api[_ -]?key|access[_ -]?key)[:=]?$/i;
  const SECRET_VALUE = /^(?:\S*[\d_=-]\S*|\S{8,})$/;
  const LABELS = {
    // [icon name (Lucide, drawn by the page), label]
    email: ["mail", "Email"], secret: ["key-round", "Password / key"], bank: ["landmark", "Bank details"], card: ["credit-card", "Card number"],
    ip: ["globe", "IP address"], id: ["fingerprint", "Device ID"], phone: ["phone", "Phone"], link: ["link", "Private link"],
    address: ["house", "Address"], date: ["cake", "Date"], code: ["hash", "Code / number"],
  };

  // lines: [{ words: [{ text, bbox:{x0,y0,x1,y1}, confidence }] }]
  // returns [{ category, text, bbox }] with one entry per sensitive word
  function classify(lines, minConf) {
    const out = [];
    for (const line of lines) {
      const words = line.words.filter(w => w.text.trim() && w.confidence >= minConf);
      if (!words.length) continue;
      let s = "", spans = [];
      for (const w of words) { const t = w.text.trim(); spans.push([s.length, s.length + t.length]); s += t + " "; }
      const cat = new Array(words.length).fill(null);
      for (const [name, re] of RULES) {
        re.lastIndex = 0;
        let m;
        while ((m = re.exec(s))) {
          // Rules with a group hide only the group (the value after "Password", not the label).
          const [a, b] = m.indices && m.indices[1] ? m.indices[1] : [m.index, m.index + m[0].trimEnd().length];
          spans.forEach(([x, y], i) => { if (!cat[i] && x < b && y > a) cat[i] = name; });
          if (m[0].length === 0) re.lastIndex++;
        }
      }
      words.forEach((w, i) => { if (cat[i]) out.push({ category: cat[i], text: w.text, bbox: w.bbox }); });
    }
    // Settings screens put "Password" and its value in two columns: pair a label with the nearest word to its right.
    const all = lines.flatMap(l => l.words.filter(w => w.text.trim() && w.confidence >= minConf));
    for (const kw of all) {
      if (!KEYWORD.test(kw.text.trim())) continue;
      const b = kw.bbox, h = b.y1 - b.y0;
      let best = null;
      for (const w of all) {
        const o = w.bbox;
        if (o.x0 <= b.x1 || o.x0 - b.x1 > 25 * h) continue;
        if (Math.min(b.y1, o.y1) - Math.max(b.y0, o.y0) < 0.5 * Math.min(h, o.y1 - o.y0)) continue;
        if (!best || o.x0 < best.bbox.x0) best = w;
      }
      if (best && SECRET_VALUE.test(best.text.trim()) && !out.some(x => x.bbox === best.bbox))
        out.push({ category: "secret", text: best.text, bbox: best.bbox });
    }
    return out;
  }
  self.Sensitive = { classify, LABELS, RULES };
})();

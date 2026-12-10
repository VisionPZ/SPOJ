(() => {
  "use strict";

  const SYMBOLS = {
    alpha: "α", beta: "β", gamma: "γ", delta: "δ", epsilon: "ε", varepsilon: "ε",
    zeta: "ζ", eta: "η", theta: "θ", vartheta: "ϑ", iota: "ι", kappa: "κ",
    lambda: "λ", mu: "μ", nu: "ν", xi: "ξ", pi: "π", rho: "ρ", sigma: "σ",
    tau: "τ", upsilon: "υ", phi: "φ", varphi: "ϕ", chi: "χ", psi: "ψ", omega: "ω",
    Gamma: "Γ", Delta: "Δ", Theta: "Θ", Lambda: "Λ", Xi: "Ξ", Pi: "Π",
    Sigma: "Σ", Upsilon: "Υ", Phi: "Φ", Psi: "Ψ", Omega: "Ω",
    infty: "∞", partial: "∂", nabla: "∇", ell: "ℓ", wp: "℘",
    times: "×", cdot: "·", cdots: "⋯", ldots: "…", dots: "…", vdots: "⋮",
    div: "÷", pm: "±", mp: "∓", ast: "∗", star: "⋆", circ: "∘", bullet: "•",
    oplus: "⊕", otimes: "⊗", odot: "⊙", ominus: "⊖",
    le: "≤", leq: "≤", ge: "≥", geq: "≥", ne: "≠", neq: "≠",
    approx: "≈", equiv: "≡", cong: "≅", sim: "∼", simeq: "≃", propto: "∝",
    ll: "≪", gg: "≫", prec: "≺", preceq: "⪯", succ: "≻", succeq: "⪰",
    in: "∈", notin: "∉", ni: "∋", subset: "⊂", subseteq: "⊆", supset: "⊃", supseteq: "⊇",
    cup: "∪", cap: "∩", setminus: "∖", emptyset: "∅", varnothing: "∅",
    forall: "∀", exists: "∃", nexists: "∄",
    land: "∧", wedge: "∧", lor: "∨", vee: "∨", neg: "¬", lnot: "¬",
    implies: "⟹", iff: "⟺", Rightarrow: "⇒", Leftarrow: "⇐", Leftrightarrow: "⇔",
    to: "→", rightarrow: "→", leftarrow: "←", leftrightarrow: "↔", mapsto: "↦", leadsto: "⇝",
    uparrow: "↑", downarrow: "↓",
    lfloor: "⌊", rfloor: "⌋", lceil: "⌈", rceil: "⌉",
    langle: "⟨", rangle: "⟩", mid: "∣", nmid: "∤", parallel: "∥", perp: "⊥",
    sum: "∑", prod: "∏", coprod: "∐", int: "∫", oint: "∮", bigcup: "⋃", bigcap: "⋂", bigoplus: "bigoplus",
    triangle: "△", angle: "∠", degree: "°", prime: "′",
    checkmark: "✓", dagger: "†"
  };

  const FUNCTIONS = new Set([
    "log", "ln", "lg", "sin", "cos", "tan", "cot", "sec", "csc", "arctan", "arcsin", "arccos",
    "min", "max", "sup", "inf", "lim", "gcd", "lcm", "mod", "bmod", "pmod",
    "det", "dim", "ker", "deg", "Pr", "exp", "arg", "rank", "popcount", "lowbit", "spf", "lca", "dist", "opt", "cross", "endpos"
  ]);

  const BB_MAP = {
    N: "ℕ", Z: "ℤ", Q: "ℚ", R: "ℝ", C: "ℂ", F: "𝔽", P: "ℙ", E: "𝔼"
  };

  const CAL_MAP = {
    A: "𝒜", B: "ℬ", C: "𝒞", D: "𝒟", E: "ℰ", F: "ℱ", G: "𝒢", H: "ℋ", I: "ℐ",
    J: "𝒥", K: "𝒦", L: "ℒ", M: "ℳ", N: "𝒩", O: "𝒪", P: "𝒫", Q: "𝒬", R: "ℛ",
    S: "𝒮", T: "𝒯", U: "𝒰", V: "𝒱", W: "𝒲", X: "𝒳", Y: "𝒴", Z: "𝒵"
  };

  const esc = (s) => s.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

  function readGroup(src, pos) {
    while (pos < src.length && src[pos] === " ") pos++;
    if (pos >= src.length) return ["", pos];
    if (src[pos] === "{") {
      let depth = 1;
      let i = pos + 1;
      while (i < src.length && depth > 0) {
        if (src[i] === "\\" && i + 1 < src.length) { i += 2; continue; }
        if (src[i] === "{") depth++;
        else if (src[i] === "}") depth--;
        i++;
      }
      return [src.slice(pos + 1, i - 1), i];
    }
    if (src[pos] === "\\") {
      let i = pos + 1;
      while (i < src.length && /[A-Za-z]/.test(src[i])) i++;
      if (i === pos + 1 && i < src.length) i++;
      return [src.slice(pos, i), i];
    }
    return [src[pos], pos + 1];
  }

  function parseLatex(src) {
    let out = "";
    let i = 0;
    while (i < src.length) {
      const ch = src[i];
      if (ch === "\\") {
        let j = i + 1;
        while (j < src.length && /[A-Za-z]/.test(src[j])) j++;
        if (j === i + 1) {
          const next = src[j] || "";
          if (next === "{" || next === "}" || next === "_" || next === "^" || next === "%") {
            out += esc(next);
            i = j + 1;
          } else if (next === "," || next === ";" || next === ":" || next === " ") {
            out += "\u2009";
            i = j + 1;
          } else if (next === "\\") {
            out += "<br>";
            i = j + 1;
          } else {
            out += esc(next);
            i = j + 1;
          }
          continue;
        }
        const cmd = src.slice(i + 1, j);
        i = j;
        if (cmd === "frac" || cmd === "dfrac" || cmd === "tfrac") {
          const [num, p1] = readGroup(src, i);
          const [den, p2] = readGroup(src, p1);
          i = p2;
          out += `<span class="math-frac"><span class="math-num">${parseLatex(num)}</span><span class="math-den">${parseLatex(den)}</span></span>`;
        } else if (cmd === "binom" || cmd === "dbinom") {
          const [top, p1] = readGroup(src, i);
          const [bot, p2] = readGroup(src, p1);
          i = p2;
          out += `<span class="math-binom"><span class="math-paren">(</span><span class="math-binom-body"><span class="math-num">${parseLatex(top)}</span><span class="math-den">${parseLatex(bot)}</span></span><span class="math-paren">)</span></span>`;
        } else if (cmd === "sqrt") {
          let rootIdx = "";
          if (src[i] === "[") {
            const close = src.indexOf("]", i);
            if (close !== -1) {
              rootIdx = src.slice(i + 1, close);
              i = close + 1;
            }
          }
          const [rad, p1] = readGroup(src, i);
          i = p1;
          out += `<span class="math-sqrt">${rootIdx ? `<sup class="math-root">${parseLatex(rootIdx)}</sup>` : ""}<span class="math-radicand">√<span class="math-overline">${parseLatex(rad)}</span></span></span>`;
        } else if (cmd === "text" || cmd === "textrm" || cmd === " operatorname" || cmd === "operatorname" || cmd === "mathrm") {
          const [txt, p1] = readGroup(src, i);
          i = p1;
          out += `<span class="math-rm">${esc(txt)}</span>`;
        } else if (cmd === "mathbf" || cmd === "boldsymbol") {
          const [txt, p1] = readGroup(src, i);
          i = p1;
          out += `<strong class="math-bf">${parseLatex(txt)}</strong>`;
        } else if (cmd === "mathbb") {
          const [txt, p1] = readGroup(src, i);
          i = p1;
          out += `<span class="math-bb">${BB_MAP[txt.trim()] || esc(txt)}</span>`;
        } else if (cmd === "mathcal") {
          const [txt, p1] = readGroup(src, i);
          i = p1;
          out += `<span class="math-cal">${CAL_MAP[txt.trim()] || esc(txt)}</span>`;
        } else if (cmd === "overline" || cmd === "bar") {
          const [txt, p1] = readGroup(src, i);
          i = p1;
          out += `<span class="math-overline">${parseLatex(txt)}</span>`;
        } else if (cmd === "hat" || cmd === "widehat") {
          const [txt, p1] = readGroup(src, i);
          i = p1;
          out += `<span class="math-accent">${parseLatex(txt)}&#770;</span>`;
        } else if (cmd === "vec" || cmd === "overrightarrow") {
          const [txt, p1] = readGroup(src, i);
          i = p1;
          out += `<span class="math-overline">${parseLatex(txt)}</span>`;
        } else if (cmd === "underbrace") {
          const [body, p1] = readGroup(src, i);
          i = p1;
          let sub = "";
          if (src[i] === "_") {
            const [s, p2] = readGroup(src, i + 1);
            sub = s;
            i = p2;
          }
          out += `<span class="math-ubrace"><span class="math-ubrace-top">${parseLatex(body)}</span>${sub ? `<span class="math-ubrace-bot">${parseLatex(sub)}</span>` : ""}</span>`;
        } else if (cmd === "left" || cmd === "right") {
          while (i < src.length && src[i] === " ") i++;
          if (src.slice(i, i + 2) === "\\{" || src.slice(i, i + 2) === "\\}") {
            out += `<span class="math-delim">${esc(src[i + 1])}</span>`;
            i += 2;
          } else if (src[i] === "\\") {
            const [g, p1] = readGroup(src, i);
            i = p1;
            out += `<span class="math-delim">${parseLatex(g)}</span>`;
          } else if (src[i] === ".") {
            i++;
          } else if (i < src.length) {
            out += `<span class="math-delim">${esc(src[i])}</span>`;
            i++;
          }
        } else if (cmd === "pmod") {
          const [m, p1] = readGroup(src, i);
          i = p1;
          out += `<span class="math-rm"> (mod ${parseLatex(m)})</span>`;
        } else if (cmd === "bmod") {
          out += `<span class="math-rm"> mod </span>`;
        } else if (cmd === "quad") {
          out += "\u2003";
        } else if (cmd === "qquad") {
          out += "\u2003\u2003";
        } else if (FUNCTIONS.has(cmd)) {
          out += `<span class="math-fn">${esc(cmd)}</span>`;
        } else if (cmd in SYMBOLS) {
          out += `<span class="math-sym">${SYMBOLS[cmd]}</span>`;
        } else {
          out += `<span class="math-rm">${esc(cmd)}</span>`;
        }
      } else if (ch === "^" || ch === "_") {
        const isSup = ch === "^";
        const [grp, p1] = readGroup(src, i + 1);
        i = p1;
        out += isSup ? `<sup class="math-sup">${parseLatex(grp)}</sup>` : `<sub class="math-sub">${parseLatex(grp)}</sub>`;
      } else if (ch === "{") {
        const [grp, p1] = readGroup(src, i);
        i = p1;
        out += parseLatex(grp);
      } else if (ch === "-") {
        out += "−";
        i++;
      } else if (/[A-Za-z]/.test(ch)) {
        out += `<var class="math-var">${ch}</var>`;
        i++;
      } else {
        out += esc(ch);
        i++;
      }
    }
    return out;
  }

  function renderMathInHtml(html) {
    if (!html || typeof html !== "string") return html;
    const blocks = [];
    let protectedHtml = html.replace(/<(pre|code|svg|script)\b[\s\S]*?<\/\1>/gi, (m) => {
      blocks.push(m);
      return `\u0000BLOCK_${blocks.length - 1}\u0000`;
    });

    // a code span whose content is LaTeX should be typeset, not shown raw
    for (let i = 0; i < blocks.length; i++) {
      const block = blocks[i];
      if (!/^<code>/i.test(block)) continue;
      const inner = block.replace(/^<code[^>]*>/i, "").replace(/<\/code>$/i, "");
      if (/\\[A-Za-z]{2,}/.test(inner) || /[_^]\{/.test(inner)) {
        blocks[i] = `<span class="math-inline">${parseLatex(inner.trim())}</span>`;
      }
    }

    protectedHtml = protectedHtml.replace(/\$\$([\s\S]+?)\$\$|\\\[([\s\S]+?)\\\]/g, (_, a, b) => {
      const expr = (a || b || "").trim();
      return `<div class="math-display" role="math" aria-label="${esc(expr)}">${parseLatex(expr)}</div>`;
    });

    protectedHtml = protectedHtml.replace(/\\\(([\s\S]+?)\\\)|\$([^$\n]+?)\$/g, (_, a, b) => {
      const expr = (a || b || "").trim();
      return `<span class="math-inline" role="math" aria-label="${esc(expr)}">${parseLatex(expr)}</span>`;
    });

    return protectedHtml.replace(/\u0000BLOCK_(\d+)\u0000/g, (_, idx) => blocks[Number(idx)]);
  }

  window.renderLatex = renderMathInHtml;
  window.parseLatexExpr = parseLatex;
})();

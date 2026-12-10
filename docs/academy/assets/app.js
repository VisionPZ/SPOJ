(() => {
  "use strict";

  const THEME_KEY = "nidvue.academy.theme";
  const PROGRESS_KEY = "nidvue.academy.progress";
  const REPO_PREFIX = "../../";
  const THEME_ORDER = ["auto", "light", "dark"];
  const ACADEMY = window.ACADEMY;

  const $ = (selector, root = document) => root.querySelector(selector);
  const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

  /* ---------------------------------------------------------------- theme */

  const themeButton = $("#theme-toggle");
  const themeLabel = $("#theme-label");

  const readThemeMode = () => {
    const stored = localStorage.getItem(THEME_KEY);
    return THEME_ORDER.includes(stored) ? stored : "auto";
  };

  const autoTheme = () => {
    const hour = new Date().getHours();
    return hour >= 19 || hour < 7 ? "dark" : "light";
  };

  const applyTheme = () => {
    const mode = readThemeMode();
    const resolved = mode === "auto" ? autoTheme() : mode;
    document.documentElement.dataset.theme = resolved;
    document.documentElement.dataset.themeMode = mode;
    if (themeLabel) {
      themeLabel.textContent =
        mode === "auto" ? `Auto · ${resolved === "dark" ? "Dark" : "Light"}` :
        mode === "light" ? "Light" : "Dark";
    }
    const meta = $('meta[name="theme-color"]');
    if (meta) meta.setAttribute("content", resolved === "dark" ? "#0b1020" : "#f7f8ff");
    document.dispatchEvent(new CustomEvent("academy:theme"));
  };

  themeButton?.addEventListener("click", () => {
    const next = THEME_ORDER[(THEME_ORDER.indexOf(readThemeMode()) + 1) % THEME_ORDER.length];
    localStorage.setItem(THEME_KEY, next);
    applyTheme();
  });

  window.setInterval(() => {
    if (readThemeMode() === "auto") applyTheme();
  }, 60000);
  document.addEventListener("visibilitychange", () => {
    if (!document.hidden && readThemeMode() === "auto") applyTheme();
  });
  applyTheme();

  /* ------------------------------------------------------------- progress */

  const loadProgress = () => {
    try {
      const parsed = JSON.parse(localStorage.getItem(PROGRESS_KEY) || "{}");
      return parsed && typeof parsed === "object" ? parsed : {};
    } catch (error) {
      return {};
    }
  };
  const saveProgress = (progress) => localStorage.setItem(PROGRESS_KEY, JSON.stringify(progress));
  const isDone = (id) => Boolean(loadProgress()[id]);

  const setDone = (id, done) => {
    const progress = loadProgress();
    if (done) progress[id] = Date.now();
    else delete progress[id];
    saveProgress(progress);
    renderProgress();
    renderNav($("#lesson-search")?.value || "");
  };

  const renderProgress = () => {
    const lessons = ACADEMY.lessonList();
    const progress = loadProgress();
    const done = lessons.filter((lesson) => progress[lesson.id]).length;
    const label = $("#progress-label");
    const fill = $("#progress-fill");
    if (label) label.textContent = `${done} / ${lessons.length}`;
    if (fill) fill.style.width = lessons.length ? `${(done / lessons.length) * 100}%` : "0%";
  };

  /* ------------------------------------------------------------------- nav */

  const nav = $("#lesson-nav");

  const renderNav = (filter = "") => {
    if (!nav) return;
    const needle = filter.trim().toLowerCase();
    const progress = loadProgress();
    const currentId = currentLessonId();
    nav.innerHTML = "";
    ACADEMY.stages.forEach((stage) => {
      const lessons = stage.lessons
        .map((id) => ACADEMY.registry[id])
        .filter(Boolean)
        .filter((lesson) => !needle || `${lesson.title} ${lesson.subtitle} ${(lesson.tags || []).join(" ")}`.toLowerCase().includes(needle));
      if (!lessons.length) return;
      const group = document.createElement("div");
      group.className = "nav-stage";
      group.innerHTML = `
        <div class="nav-stage-head">
          <span class="nav-stage-index">${stage.index}</span>
          <span class="nav-stage-title">${stage.title}</span>
        </div>
        <ul class="nav-lessons">
          ${lessons.map((lesson) => {
            const variants = (ACADEMY.variants && ACADEMY.variants[lesson.id]) || [];
            const isOpen = lesson.id === currentId;
            return `
            <li class="nav-chapter ${isOpen ? "open" : ""}">
              <a class="nav-link ${progress[lesson.id] ? "done" : ""} ${lesson.id === currentId ? "active" : ""}" href="#/lesson/${lesson.id}">
                <span class="nav-link-text">${lesson.title}</span>
                ${variants.length ? `<span class="nav-count" title="${variants.length} categories">${variants.length}</span>` : ""}
              </a>
              ${variants.length ? `
                <ul class="nav-subs" ${isOpen ? "" : "hidden"}>
                  ${variants.map((v) => `
                    <li>
                      <a class="nav-sub-link" href="#/lesson/${lesson.id}/${v.key}">${v.name}</a>
                    </li>`).join("")}
                </ul>` : ""}
            </li>`;
          }).join("")}
        </ul>`;
      nav.appendChild(group);
    });
    if (!nav.children.length) nav.innerHTML = `<p class="empty-state">No lessons match “${filter}”.</p>`;
  };

  /* ---------------------------------------------------------------- router */

  const main = $("#main");

  const currentLessonId = () => {
    const match = location.hash.match(/^#\/lesson\/([\w-]+)/);
    return match ? match[1] : null;
  };

  const currentVariantKey = () => {
    const match = location.hash.match(/^#\/lesson\/[\w-]+\/([\w-]+)/);
    return match ? match[1] : null;
  };

  const route = () => {
    const id = currentLessonId();
    if (id && ACADEMY.registry[id]) {
      renderLesson(ACADEMY.registry[id]);
      const key = currentVariantKey();
      if (key) {
        const target = document.getElementById(`variant-${key}`);
        if (target) {
          target.scrollIntoView({ block: "start", behavior: "instant" in window ? "instant" : "auto" });
          target.classList.add("variant-flash");
          setTimeout(() => target.classList.remove("variant-flash"), 1400);
        }
      }
    } else {
      renderHome();
    }
    renderNav($("#lesson-search")?.value || "");
    if (!currentVariantKey()) {
      main.focus({ preventScroll: true });
      window.scrollTo({ top: 0, behavior: "instant" in window ? "instant" : "auto" });
    }
  };

  /* ---------------------------------------------------------------- render */

  const stageOf = (lesson) => ACADEMY.stages.find((stage) => stage.id === lesson.stage);

  const lessonMetaChips = (lesson) => `
    <span class="meta-chip level">${"◆".repeat(lesson.level || 1)}${"◇".repeat(Math.max(0, 5 - (lesson.level || 1)))} Level ${lesson.level || 1}</span>
    <span class="meta-chip">
      <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8"/><path d="M12 8v4l3 2"/></svg>
      ${lesson.minutes || 10} min
    </span>
    <span class="meta-chip">${stageOf(lesson)?.title || ""}</span>
  `;

  const renderMath = (html) => (window.renderLatex ? window.renderLatex(html) : html);

  const renderCodeBlock = (block) => `
    <div class="code-card">
      <div class="code-head">
        <span class="code-title">${renderMath(block.title || "Implementation")}</span>
        <span class="code-lang">${block.lang || "cpp"}</span>
      </div>
      <pre><code>${highlight(block.text, block.lang || "cpp")}</code></pre>
      ${block.note ? `<div class="code-note">${renderMath(block.note)}</div>` : ""}
    </div>`;

  const STAGE_NAMES = [
    "1 · The Problem",
    "2 · How It Works, Slowly",
    "3 · The Precise Rule",
    "4 · Making It Fast",
    "5 · Real Problems"
  ];

  const renderSteps = (steps) => {
    if (!steps || !steps.length) return "";
    return `
      <div class="layer-walk">
        <div class="layer-walk-head">Worked example, one step at a time</div>
        <ol class="layer-walk-list">
          ${steps.map((step) => `
            <li>
              <div class="layer-walk-step">${renderMath(step.text)}</div>
              ${step.result ? `<div class="layer-walk-result">${renderMath(step.result)}</div>` : ""}
            </li>`).join("")}
        </ol>
      </div>`;
  };

  const renderLayers = (lesson) => {
    const rawSegments = (ACADEMY.segments && ACADEMY.segments[lesson.id]) || [];
    if (!rawSegments.length) return "";
    const sc = window.getChapterSchema ? window.getChapterSchema(lesson.id) : null;
    const lessonCodes = lesson.code || [];
    const walkthrough = ACADEMY.walkthroughs && ACADEMY.walkthroughs[lesson.id];

    const segments = rawSegments.slice();
    if (segments.length < 5 && sc) {
      segments.push({
        level: "Synthesis",
        tag: "summary",
        title: `Where this is used, and how to check yourself`,
        body: `
<p><strong>In one sentence:</strong> ${lesson.subtitle || ""}</p>
<p><strong>The rule to remember:</strong></p>
${sc.mathFormula}
<p><strong>Common ways this goes wrong:</strong></p>
<ul>${(lesson.pitfalls || []).slice(0, 3).map((p) => `<li>${p}</li>`).join("")}</ul>`,
        steps: [
          { text: "Check the rule against one tiny case you can compute by hand.", result: sc.synthTrace },
          { text: "Only then run the code on a larger input." }
        ],
        code: [{
          title: `Check it yourself (Nim)`,
          lang: "nim",
          text: sc.synthCode,
          note: "Every assertion below is a small case you can verify on paper first."
        }],
        caseRef: lesson.caseStudy ? {
          code: lesson.caseStudy.code,
          path: lesson.caseStudy.path,
          text: `${lesson.caseStudy.title}`
        } : null
      });
    }

    return `
      <section class="layers">
        <div class="layers-head">
          <div class="case-eyebrow">Read in order</div>
          <h2>Five passes over the same idea</h2>
          <p>Each pass adds one layer: first a plain situation, then a worked example, then the rule, then the code, then where it appears in real problems. Stop whenever the idea is clear.</p>
        </div>
        <ol class="layers-list">
          ${segments.map((segment, index) => {
            const diagramHtml = window.getLayerDiagram ? window.getLayerDiagram(lesson.id, index, lesson.title) : "";
            let layerCodes = (segment.code && segment.code.length) ? segment.code : [];
            if (!layerCodes.length) {
              const pool = lessonCodes.slice();
              if (walkthrough && walkthrough.code) pool.push(walkthrough.code);
              if (pool.length) {
                const lineCount = (block) => (block.text || "").split("\n").length;
                const ordered = (index < 2)
                  ? pool.slice().sort((a, b) => lineCount(a) - lineCount(b))
                  : pool;
                const picked = ordered[index % ordered.length];
                layerCodes = [index < 2
                  ? { ...picked, title: `A first look at the code — ${picked.title || "this chapter's implementation"}` }
                  : picked];
              }
            }
            const caseRef = segment.caseRef || ((index === 4 || index === segments.length - 1) && lesson.practice && lesson.practice.length ? {
              code: lesson.practice[0].code,
              path: lesson.practice[0].path,
              text: `Try it: ${lesson.practice[0].code}`
            } : null);
            return `
            <li class="layer" data-level="${(segment.level || "Beginner").toLowerCase()}">
              <div class="layer-rail">
                <span class="layer-number">${String(index + 1).padStart(2, "0")}</span>
                <span class="layer-line" aria-hidden="true"></span>
              </div>
              <div class="layer-content">
                <div class="layer-meta">
                  <span class="layer-level">${STAGE_NAMES[index] || segment.level || "Stage"}</span>
                  ${segment.tag ? `<span class="layer-tag">${segment.tag}</span>` : ""}
                </div>
                <h3>${renderMath(segment.title)}</h3>
                ${segment.hook ? `<div class="layer-hook">${renderMath(segment.hook)}</div>` : ""}
                ${diagramHtml}
                ${renderSteps(segment.steps)}
                ${segment.insight ? `<div class="layer-insight"><span class="layer-insight-label">The idea in one sentence</span>${renderMath(segment.insight)}</div>` : ""}
                ${segment.math ? `<div class="layer-math">${renderMath(segment.math)}</div>` : ""}
                <div class="layer-text">${renderMath(segment.body)}</div>
                ${layerCodes.map(renderCodeBlock).join("")}
                ${caseRef ? `
                  <a class="layer-case" href="${REPO_PREFIX}${caseRef.path}/README.md">
                    <span class="layer-case-code">${caseRef.code}</span>
                    <span>${renderMath(caseRef.text || "See the case in this repository")}</span>
                  </a>` : ""}
              </div>
            </li>`;
          }).join("")}
        </ol>
      </section>`;
  };

  const renderVariants = (lesson) => {
    const list = (ACADEMY.variants && ACADEMY.variants[lesson.id]) || [];
    if (!list.length) return "";

    const rows = list.map((v) => `
      <tr>
        <td><strong>${renderMath(v.name)}</strong></td>
        <td class="num">${renderMath(v.time || "—")}</td>
        <td class="num">${renderMath(v.space || "—")}</td>
        <td class="num">${v.stable === true ? "yes" : v.stable === false ? "no" : "—"}</td>
        <td>${renderMath(v.bestWhen || v.tagline || "")}</td>
      </tr>`).join("");

    return `
      <section class="variants">
        <div class="variants-head">
          <div class="case-eyebrow">Categories in this chapter</div>
          <h2>Every common variant, with its own picture and code</h2>
          <p>${list.length} categories. Each one below has an animation, an implementation, its cost, and the case where it is the right choice. The comparison chart at the end puts them side by side.</p>
        </div>

        <div class="variant-jump">
          ${list.map((v) => `<a href="#/lesson/${lesson.id}/${v.key}" data-variant-jump="${v.key}">${v.name}</a>`).join("")}
        </div>

        ${list.map((v, i) => `
          <article class="variant" id="variant-${v.key}">
            <header class="variant-head">
              <span class="variant-index">${String(i + 1).padStart(2, "0")}</span>
              <div class="variant-title-wrap">
                <h3>${renderMath(v.name)}</h3>
                <p class="variant-tagline">${renderMath(v.tagline || "")}</p>
              </div>
              <div class="variant-badges">
                <span class="variant-badge">time ${renderMath(v.time || "—")}</span>
                <span class="variant-badge">space ${renderMath(v.space || "—")}</span>
                ${v.stable === true ? '<span class="variant-badge stable">stable</span>' : ""}
                ${v.stable === false ? '<span class="variant-badge unstable">not stable</span>' : ""}
              </div>
            </header>

            <div class="variant-body">
              <div class="variant-left">
                <div class="variant-block">
                  <h4>The idea</h4>
                  <div class="variant-text">${renderMath(v.idea || "")}</div>
                </div>
                ${v.steps && v.steps.length ? `
                  <div class="variant-block">
                    <h4>Step by step</h4>
                    <ol class="variant-steps">
                      ${v.steps.map((s) => `<li>${renderMath(s)}</li>`).join("")}
                    </ol>
                  </div>` : ""}
                ${v.bestWhen ? `
                  <div class="variant-block">
                    <h4>Choose it when</h4>
                    <div class="variant-text">${renderMath(v.bestWhen)}</div>
                  </div>` : ""}
                ${v.cost ? `
                  <div class="variant-block">
                    <h4>Cost, in detail</h4>
                    <div class="variant-text">${renderMath(v.cost)}</div>
                  </div>` : ""}
              </div>

              <div class="variant-right">
                <div class="variant-anim" data-variant-anim="${v.key}"></div>
                ${v.code ? renderCodeBlock(v.code) : ""}
              </div>
            </div>

            ${v.caseRef ? `
              <a class="layer-case" href="${REPO_PREFIX}${v.caseRef.path}/README.md">
                <span class="layer-case-code">${v.caseRef.code}</span>
                <span>${renderMath(v.caseRef.text || "See this category in a real problem")}</span>
              </a>` : ""}
          </article>`).join("")}

        <div class="variant-compare">
          <h3>Side by side</h3>
          <p>The chart the chapter promised: every category against the same columns.</p>
          <div class="variant-table-wrap">
            <table class="variant-table">
              <thead>
                <tr><th>Category</th><th>Time</th><th>Space</th><th>Stable</th><th>Reach for it when</th></tr>
              </thead>
              <tbody>${rows}</tbody>
            </table>
          </div>
          ${lesson.variantSummary ? `<div class="variant-summary">${renderMath(lesson.variantSummary)}</div>` : ""}
        </div>
      </section>`;
  };

  const renderWalkthrough = (lesson) => {
    const walkthrough = ACADEMY.walkthroughs && ACADEMY.walkthroughs[lesson.id];
    if (!walkthrough) return "";
    return `
      <section class="walkthrough">
        <div class="walkthrough-head">
          <div class="case-eyebrow">Solved end to end</div>
          <h2>${renderMath(walkthrough.title || `Solving ${walkthrough.problem}`)}</h2>
          ${walkthrough.intro ? `<p>${renderMath(walkthrough.intro)}</p>` : ""}
        </div>
        <ol class="walkthrough-steps">
          ${(walkthrough.steps || []).map((step) => `
            <li>
              <span class="walkthrough-label">${renderMath(step.label)}</span>
              <div class="walkthrough-text">${renderMath(step.text)}</div>
            </li>`).join("")}
        </ol>
        ${walkthrough.code ? renderCodeBlock(walkthrough.code) : ""}
        ${walkthrough.path ? `
          <a class="case-link" href="${REPO_PREFIX}${walkthrough.path}/README.md">
            Open the repository write-up
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
          </a>` : ""}
      </section>`;
  };

  const renderHome = () => {
    const lessons = ACADEMY.lessonList();
    const progress = loadProgress();
    const next = lessons.find((lesson) => !progress[lesson.id]) || lessons[0];
    main.innerHTML = `
      <div class="hero">
        <span class="hero-eyebrow">Nidvue &middot; Algorithmist</span>
        <h1>From zero to <span class="grad">algorithm mastery</span>, one proved idea at a time.</h1>
        <p class="hero-lead">
          A progressive curriculum for software engineers: cost models, data structures,
          graphs, dynamic programming, strings, number theory, flows and contest craft.
          Every lesson pairs a plain-language explanation with an animated lab, analyzed code,
          and a real problem from this repository.
        </p>
        <div class="hero-actions">
          <a class="button button-primary" href="#/lesson/${next.id}">
            ${progress[next.id] ? "Start the path" : "Continue your path"}
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
          </a>
          <a class="button button-ghost" href="#/lesson/counting-work">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 19V5M4 19h16M8 15l3-4 3 2 4-6"/></svg>
            Start with foundations
          </a>
        </div>
        <div class="hero-stats">
          <div class="hero-stat"><strong>${lessons.length}</strong><span>Lessons</span></div>
          <div class="hero-stat"><strong>${ACADEMY.stages.length}</strong><span>Stages</span></div>
          <div class="hero-stat"><strong>1500+</strong><span>Solved problems behind it</span></div>
          <div class="hero-stat"><strong>20</strong><span>Hard-case classes per proof</span></div>
        </div>
      </div>

      <section class="home-section">
        <h2>The path</h2>
        <p>Five stages, each building on the last. Start anywhere, but the order is designed to make every later idea feel inevitable.</p>
        <div class="stage-grid">
          ${ACADEMY.stages.map((stage) => `
            <a class="stage-card" href="#/lesson/${stage.lessons[0]}">
              <span class="stage-index">STAGE ${stage.index}</span>
              <h3>${stage.title}</h3>
              <p>${stage.tagline}</p>
              <span class="stage-count">${stage.lessons.length} lessons</span>
            </a>`).join("")}
        </div>
      </section>

      <section class="home-section">
        <h2>How each lesson works</h2>
        <p>A fixed rhythm, so you always know where you are.</p>
        <div class="how-grid">
          <div class="how-card">
            <h3><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 5h16M4 12h10M4 19h7"/></svg>Plain words first</h3>
            <p>The idea is stated before any notation, with one analogy tied to the real objects of the problem.</p>
          </div>
          <div class="how-card">
            <h3><svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/></svg>Animated lab</h3>
            <p>Step through the algorithm frame by frame. Pause on any state; the caption explains what changed.</p>
          </div>
          <div class="how-card">
            <h3><svg viewBox="0 0 24 24" aria-hidden="true"><path d="m8 6-6 6 6 6M16 6l6 6-6 6"/></svg>Code you can read</h3>
            <p>A compact implementation with a line-by-line analysis of the tricky parts, not a wall of source.</p>
          </div>
          <div class="how-card">
            <h3><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3v18M5 10l7-7 7 7"/></svg>Then prove it</h3>
            <p>A real judge problem, a checkpoint quiz, and the pitfalls that actually cause wrong answers.</p>
          </div>
        </div>
      </section>

      <section class="home-section">
        <h2>Why this curriculum exists</h2>
        <p>
          The material is distilled from a repository of more than 1500 solved judge problems,
          each verified locally against a generated oracle and an extended 20-class hard-case suite.
          That is the difference between “I have seen this algorithm” and “I can make it pass.”
          The lessons teach the first; the discipline teaches the second.
        </p>
      </section>`;
  };

  const renderLesson = (lesson) => {
    const stage = stageOf(lesson);
    const lessons = ACADEMY.lessonList();
    const position = lessons.findIndex((item) => item.id === lesson.id);
    const previous = lessons[position - 1];
    const next = lessons[position + 1];
    const done = isDone(lesson.id);

    const codeCards = (lesson.code || []).map(renderCodeBlock).join("");

    const practice = (lesson.practice || []).map((item) => `
      <a class="practice-chip" href="${REPO_PREFIX}${item.path}/README.md">
        <code>${item.code}</code><span>${item.title || "Problem write-up"}</span>
      </a>`).join("");

    const pitfalls = (lesson.pitfalls || []).map((item) => `<li>${renderMath(item)}</li>`).join("");

    const quiz = lesson.quiz ? `
      <section class="quiz" data-quiz>
        <div class="quiz-head">Checkpoint</div>
        <h3>${renderMath(lesson.quiz.question)}</h3>
        <div class="quiz-options">
          ${lesson.quiz.options.map((option, index) => `
            <button class="quiz-option" type="button" data-index="${index}">
              <span class="letter">${String.fromCharCode(65 + index)}</span>
              <span>${renderMath(option)}</span>
            </button>`).join("")}
        </div>
        <p class="quiz-explain">${renderMath(lesson.quiz.explanation || "")}</p>
      </section>` : "";

    main.innerHTML = `
      <article class="lesson">
        <div class="lesson-eyebrow">
          <span>${stage.title}</span><span class="sep"></span><span>Lesson ${String(position + 1).padStart(2, "0")}</span>
        </div>
        <h1>${lesson.title}</h1>
        <p class="lesson-sub">${lesson.subtitle}</p>
        <div class="lesson-meta">${lessonMetaChips(lesson)}</div>

        <section class="objectives">
          <h2>After this lesson you can</h2>
          <ul>${(lesson.objectives || []).map((item) => `<li>${renderMath(item)}</li>`).join("")}</ul>
        </section>

        <div class="prose">${renderMath(lesson.body)}</div>

        ${renderVariants(lesson)}

        ${renderLayers(lesson)}

        <div class="lab-mount" data-lab="${lesson.lab || ""}"></div>

        ${codeCards}

        ${lesson.caseStudy ? `
          <aside class="case-card">
            <div class="case-eyebrow">Case study from the repository</div>
            <h3><code>${lesson.caseStudy.code}</code> - ${renderMath(lesson.caseStudy.title)}</h3>
            <p>${renderMath(lesson.caseStudy.text)}</p>
            <a class="case-link" href="${REPO_PREFIX}${lesson.caseStudy.path}/README.md">
              Read the full write-up
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6"/></svg>
            </a>
          </aside>` : ""}

        ${renderWalkthrough(lesson)}

        ${pitfalls ? `
          <aside class="pitfalls">
            <h3><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3 2 21h20L12 3Z"/><path d="M12 9v5M12 17.5v.5"/></svg>Where this goes wrong in practice</h3>
            <ul>${pitfalls}</ul>
          </aside>` : ""}

        ${practice ? `
          <section class="practice">
            <h3><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 19V5M4 19h16M8 15l3-4 3 2 4-6"/></svg>Practice in this repository</h3>
            <div class="practice-list">${practice}</div>
          </section>` : ""}

        ${quiz}

        <div class="complete-row">
          <span class="complete-note">${done ? "Completed. Revisit any time." : "Finished the lesson? Mark it to move your progress forward."}</span>
          <button class="complete-btn ${done ? "done" : ""}" type="button" id="complete-button">
            <svg viewBox="0 0 24 24" aria-hidden="true"><path d="m5 12 5 5L20 7"/></svg>
            ${done ? "Completed" : "Mark as complete"}
          </button>
        </div>

        <nav class="pager" aria-label="Lesson navigation">
          ${previous ? `<a href="#/lesson/${previous.id}"><span class="pager-label">Previous</span><span class="pager-title">${previous.title}</span></a>` : ""}
          ${next ? `<a class="next" href="#/lesson/${next.id}"><span class="pager-label">Next lesson</span><span class="pager-title">${next.title}</span></a>` : ""}
        </nav>
      </article>`;

    const labMount = $(".lab-mount", main);
    if (lesson.lab && window.LABS && window.LABS[lesson.lab] && labMount) {
      window.createLab(labMount, window.LABS[lesson.lab]);
    } else if (labMount) {
      labMount.remove();
    }

    const variantList = (ACADEMY.variants && ACADEMY.variants[lesson.id]) || [];
    variantList.forEach((v) => {
      if (!v.anim || !window.mountVariantLab) return;
      const host = $(`[data-variant-anim="${v.key}"]`, main);
      if (host) window.mountVariantLab(host, v.anim);
    });

    $$("[data-variant-jump]", main).forEach((link) => {
      link.addEventListener("click", (event) => {
        event.preventDefault();
        const key = link.dataset.variantJump;
        const target = $(`#variant-${key}`, main);
        if (target) {
          target.scrollIntoView({ block: "start" });
          target.classList.add("variant-flash");
          setTimeout(() => target.classList.remove("variant-flash"), 1400);
          history.replaceState(null, "", `#/lesson/${lesson.id}/${key}`);
          renderNav($("#lesson-search")?.value || "");
        }
      });
    });

    $("#complete-button")?.addEventListener("click", () => {
      setDone(lesson.id, !isDone(lesson.id));
      renderLesson(lesson);
    });

    $$(".quiz-option", main).forEach((button) => {
      button.addEventListener("click", () => {
        const index = Number(button.dataset.index);
        const correct = index === lesson.quiz.answer;
        $$(".quiz-option", main).forEach((option, optionIndex) => {
          option.disabled = true;
          if (optionIndex === lesson.quiz.answer) option.classList.add("correct");
        });
        if (!correct) button.classList.add("wrong");
        $(".quiz-explain", main)?.classList.add("show");
      });
    });
  };

  /* ------------------------------------------------------------ highlighter */

  const escapeHtml = (text) => text
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");

  const LANG_RULES = {
    cpp: {
      pattern: /(\/\/[^\n]*|\/\*[\s\S]*?\*\/)|(^[ \t]*#[a-z]+[^\n]*)|("(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(\b\d[\d']*(?:\.\d+)?(?:[eE][+-]?\d+)?\b)|(\b(?:int|long|short|char|bool|float|double|void|unsigned|signed|size_t|auto|const|static|struct|class|enum|union|typedef|using|namespace|template|typename|public|private|protected|virtual|override|final|inline|constexpr|noexcept|extern|volatile|mutable|explicit|friend|operator|new|delete|this|nullptr|true|false|return|if|else|for|while|do|switch|case|default|break|continue|goto|try|catch|throw|sizeof|static_cast|reinterpret_cast|const_cast|dynamic_cast)\b)|(\b[A-Za-z_]\w*(?=\s*\())/gm,
      classes: ["com", "pre", "str", "num", "kw", "fn"]
    },
    nim: {
      pattern: /(#[^\n]*)|("""[\s\S]*?"""|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(\b\d[\d_]*(?:\.\d+)?\b)|(\b(?:proc|func|method|iterator|template|macro|type|object|ref|ptr|var|let|const|if|elif|else|when|case|of|for|in|while|block|break|continue|return|yield|discard|import|from|export|include|as|and|or|not|xor|div|mod|shl|shr|is|isnot|nil|true|false|int|int8|int16|int32|int64|uint|uint64|float|float64|bool|char|string|seq|array|openArray|set|tuple|range|void|new|result)\b)|(\b[A-Za-z_]\w*(?=\s*\())/gm,
      classes: ["com", "str", "num", "kw", "fn"]
    },
    py: {
      pattern: /(#[^\n]*)|("""[\s\S]*?"""|'''[\s\S]*?'''|"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')|(\b\d[\d_]*(?:\.\d+)?\b)|(\b(?:def|class|return|if|elif|else|for|while|in|not|and|or|is|None|True|False|import|from|as|with|try|except|finally|raise|yield|lambda|pass|break|continue|global|nonlocal|assert|del|async|await|match|case)\b)|(\b(?:int|str|list|dict|set|tuple|range|len|min|max|sum|sorted|enumerate|zip|map|filter|pow|print|open|input|abs|any|all)\b)/gm,
      classes: ["com", "str", "num", "kw", "fn"]
    }
  };

  function highlight(code, lang) {
    const rules = LANG_RULES[lang] || LANG_RULES.cpp;
    let output = "";
    let last = 0;
    code.replace(rules.pattern, (match, ...groups) => {
      const offset = groups[groups.length - 2];
      output += escapeHtml(code.slice(last, offset));
      const index = groups.slice(0, rules.classes.length).findIndex((group) => group !== undefined);
      const cls = rules.classes[index] || "kw";
      output += `<span class="tok-${cls}">${escapeHtml(match)}</span>`;
      last = offset + match.length;
      return match;
    });
    output += escapeHtml(code.slice(last));
    return output;
  }

  /* -------------------------------------------------------------- chrome */

  $("#search-toggle")?.addEventListener("click", () => {
    const wrap = $("#search-wrap");
    const button = $("#search-toggle");
    const open = wrap.hidden;
    wrap.hidden = !open;
    button.setAttribute("aria-expanded", String(open));
    if (open) $("#lesson-search").focus();
  });

  $("#lesson-search")?.addEventListener("input", (event) => renderNav(event.target.value));

  document.addEventListener("keydown", (event) => {
    if (event.key === "/" && !/input|textarea|select/i.test(document.activeElement.tagName)) {
      event.preventDefault();
      const wrap = $("#search-wrap");
      if (wrap.hidden) $("#search-toggle").click();
      $("#lesson-search").focus();
    }
  });

  window.addEventListener("hashchange", route);
  renderProgress();
  route();
})();

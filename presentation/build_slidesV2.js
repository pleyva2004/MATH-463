// build_slides.js
// Generates the case-study slide deck for the Immigrant Health Summit analysis.

const pptxgen = require("pptxgenjs");
const path = require("path");

const pres = new pptxgen();
pres.layout = "LAYOUT_16x9"; // 10" x 5.625"
pres.author = "Pablo Leyva";
pres.title  = "Choosing the Right Test for Ordinal Categorical Data";

// ====================================================================
// PALETTE
// ====================================================================
const NAVY    = "1E3A5F";   // primary
const NAVY_DK = "0F1E33";   // darker for title slide
const CORAL   = "E07B5B";   // "wrong approach" accent
const BLUE    = "4A7BA6";   // "right approach" accent
const TEAL    = "2C7B7B";   // results accent
const INK     = "1E293B";   // body text
const MUTED   = "64748B";   // captions / secondary
const LIGHT   = "F1F5F9";   // card fills
const BORDER  = "CBD5E1";   // dividers

// Helper: numbered circle
function numberCircle(slide, n, x, y, size, fill, textColor) {
  slide.addShape(pres.shapes.OVAL, {
    x, y, w: size, h: size, fill: { color: fill }, line: { color: fill },
  });
  slide.addText(String(n), {
    x, y, w: size, h: size, align: "center", valign: "middle",
    fontFace: "Calibri", fontSize: 20, bold: true, color: textColor || "FFFFFF",
    margin: 0,
  });
}

// ====================================================================
// SLIDE 1: TITLE
// ====================================================================
{
  const s = pres.addSlide();
  s.background = { color: NAVY_DK };

  s.addText("Choosing the Right Test for", {
    x: 0.7, y: 1.3, w: 9, h: 0.7,
    fontFace: "Calibri", fontSize: 36, bold: false, color: "FFFFFF",
    margin: 0,
  });
  s.addText("Ordinal Categorical Data", {
    x: 0.7, y: 1.95, w: 9, h: 0.8,
    fontFace: "Calibri", fontSize: 44, bold: true, color: "FFFFFF",
    margin: 0,
  });

  s.addText("A case study from the Immigrant Health Curriculum Summit", {
    x: 0.7, y: 2.95, w: 9, h: 0.45,
    fontFace: "Calibri", fontSize: 18, italic: true, color: "CADCFC",
    margin: 0,
  });

  // Bottom meta
  s.addText("Pablo Leyva", {
    x: 0.7, y: 4.55, w: 5, h: 0.35,
    fontFace: "Calibri", fontSize: 14, bold: true, color: "FFFFFF", margin: 0,
  });
  s.addText("MATH 463  ·  Spring 2026", {
    x: 0.7, y: 4.9, w: 5, h: 0.3,
    fontFace: "Calibri", fontSize: 12, color: "CADCFC", margin: 0,
  });
}

// ====================================================================
// SLIDE 2: BACKGROUND & DATA
// ====================================================================
{
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };

  s.addText("Background", {
    x: 0.6, y: 0.4, w: 9, h: 0.6,
    fontFace: "Calibri", fontSize: 28, bold: true, color: NAVY, margin: 0,
  });

  // Left side: context paragraph
  s.addText(
    "The Immigrant Health Curriculum Summit collected anonymous surveys " +
    "from health professionals and community partners before and after the event. " +
    "Each survey recorded organization, role, and Likert responses on comfort and " +
    "frequency of engaging with immigrant patients on specific health topics.",
    {
      x: 0.6, y: 1.2, w: 5.3, h: 1.6,
      fontFace: "Calibri", fontSize: 14, color: INK, paraSpaceAfter: 6, margin: 0,
    }
  );

  s.addText("Research question", {
    x: 0.6, y: 3.0, w: 5.3, h: 0.35,
    fontFace: "Calibri", fontSize: 13, bold: true, color: MUTED, margin: 0,
  });
  s.addText(
    "Did the Summit shift respondents' comfort discussing immigrant health topics, " +
    "and does the shift differ by role or organization?",
    {
      x: 0.6, y: 3.35, w: 5.3, h: 1.4,
      fontFace: "Calibri", fontSize: 15, italic: true, color: INK, margin: 0,
    }
  );

  // Right side: two big stat callouts
  s.addShape(pres.shapes.RECTANGLE, {
    x: 6.4, y: 1.2, w: 3.0, h: 1.6, fill: { color: LIGHT }, line: { color: LIGHT },
  });
  s.addText("85", {
    x: 6.4, y: 1.25, w: 3.0, h: 0.95, align: "center", valign: "middle",
    fontFace: "Calibri", fontSize: 60, bold: true, color: NAVY, margin: 0,
  });
  s.addText("PRE-SUMMIT RESPONDENTS", {
    x: 6.4, y: 2.25, w: 3.0, h: 0.45, align: "center", valign: "middle",
    fontFace: "Calibri", fontSize: 10, bold: true, color: MUTED, charSpacing: 3, margin: 0,
  });

  s.addShape(pres.shapes.RECTANGLE, {
    x: 6.4, y: 3.0, w: 3.0, h: 1.6, fill: { color: LIGHT }, line: { color: LIGHT },
  });
  s.addText("49", {
    x: 6.4, y: 3.05, w: 3.0, h: 0.95, align: "center", valign: "middle",
    fontFace: "Calibri", fontSize: 60, bold: true, color: TEAL, margin: 0,
  });
  s.addText("POST-SUMMIT RESPONDENTS", {
    x: 6.4, y: 4.05, w: 3.0, h: 0.45, align: "center", valign: "middle",
    fontFace: "Calibri", fontSize: 10, bold: true, color: MUTED, charSpacing: 3, margin: 0,
  });

  s.addText("Anonymous, unpaired samples", {
    x: 6.4, y: 4.75, w: 3.0, h: 0.3, align: "center",
    fontFace: "Calibri", fontSize: 11, italic: true, color: MUTED, margin: 0,
  });
}

// ====================================================================
// SLIDE 3: THE NAIVE APPROACH (T-TEST)
// ====================================================================
{
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };

  s.addText("Approach 1: Hypothesis Test on Means", {
    x: 0.6, y: 0.4, w: 9, h: 0.6,
    fontFace: "Calibri", fontSize: 26, bold: true, color: NAVY, margin: 0,
  });
  s.addText("Treat the 5-point comfort scale as continuous, coded 0–4", {
    x: 0.6, y: 0.95, w: 9, h: 0.35,
    fontFace: "Calibri", fontSize: 14, italic: true, color: MUTED, margin: 0,
  });

  // Summary table
  s.addTable(
    [
      [
        { text: "GROUP", options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 11, align: "left" } },
        { text: "n",     options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 11, align: "center" } },
        { text: "MEAN",  options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 11, align: "center" } },
        { text: "SD",    options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 11, align: "center" } },
      ],
      [
        { text: "Pre-summit",  options: { color: INK, fontSize: 14, align: "left" } },
        { text: "77",          options: { color: INK, fontSize: 14, align: "center" } },
        { text: "2.21",        options: { color: INK, fontSize: 14, align: "center" } },
        { text: "1.14",        options: { color: INK, fontSize: 14, align: "center" } },
      ],
      [
        { text: "Post-summit", options: { color: INK, fontSize: 14, align: "left", bold: true } },
        { text: "43",          options: { color: INK, fontSize: 14, align: "center", bold: true } },
        { text: "3.05",        options: { color: INK, fontSize: 14, align: "center", bold: true } },
        { text: "0.75",        options: { color: INK, fontSize: 14, align: "center", bold: true } },
      ],
    ],
    {
      x: 0.6, y: 1.6, w: 5.2, colW: [1.8, 0.9, 1.25, 1.25],
      rowH: [0.42, 0.55, 0.55],
      border: { pt: 1, color: BORDER },
    }
  );

  // Right side: t-test result
  s.addShape(pres.shapes.RECTANGLE, {
    x: 6.4, y: 1.6, w: 3.0, h: 2.5, fill: { color: LIGHT }, line: { color: LIGHT },
  });
  s.addText("Welch's t-test", {
    x: 6.4, y: 1.75, w: 3.0, h: 0.3, align: "center",
    fontFace: "Calibri", fontSize: 11, bold: true, color: MUTED, charSpacing: 2, margin: 0,
  });
  s.addText("t = 4.83", {
    x: 6.4, y: 2.05, w: 3.0, h: 0.5, align: "center",
    fontFace: "Calibri", fontSize: 24, bold: true, color: INK, margin: 0,
  });
  s.addText("p < 0.001", {
    x: 6.4, y: 2.65, w: 3.0, h: 0.8, align: "center", valign: "middle",
    fontFace: "Calibri", fontSize: 36, bold: true, color: CORAL, margin: 0,
  });
  s.addText("\"Significant\"", {
    x: 6.4, y: 3.55, w: 3.0, h: 0.4, align: "center",
    fontFace: "Calibri", fontSize: 12, italic: true, color: MUTED, margin: 0,
  });

  // Bottom: the setup for the next slide
  s.addText("But is this the right test for ordinal categorical data?", {
    x: 0.6, y: 4.65, w: 9, h: 0.5,
    fontFace: "Calibri", fontSize: 18, italic: true, bold: true, color: CORAL,
    align: "center", margin: 0,
  });
}

// ====================================================================
// SLIDE 4: WHY THE T-TEST IS WRONG (3 REASONS)
// ====================================================================
{
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };

  s.addText("Why the t-test is the wrong tool", {
    x: 0.6, y: 0.4, w: 9, h: 0.6,
    fontFace: "Calibri", fontSize: 26, bold: true, color: NAVY, margin: 0,
  });

  // Three cards
  const cardY = 1.4;
  const cardH = 3.5;
  const cardW = 2.95;
  const cardYs = [0.6, 3.65, 6.7];
  const reasons = [
    {
      title: "Categorical,\nnot continuous",
      body: "Likert options are ordered categories. Coding them 0–4 is a labelling convenience — it doesn't make the gap from Slightly→Somewhat equal the gap from Very→Extremely.",
    },
    {
      title: "Means hide\ndistribution shape",
      body: null,  // use rich text below
      richBody: [
        { text: "Two samples can share the same mean but have totally different distributions. The substantive question is whether the " },
        { text: "pattern", options: { italic: true } },
        { text: " of responses shifted — not whether the average moved." },
      ],
    },
    {
      title: "Alternatives\nalso don't fit",
      body: "Wilcoxon assumes continuous data with ties. McNemar requires paired observations — these surveys are anonymous and unpaired. Regression needs a continuous outcome.",
    },
  ];

  reasons.forEach((r, i) => {
    const x = cardYs[i];
    s.addShape(pres.shapes.RECTANGLE, {
      x, y: cardY, w: cardW, h: cardH, fill: { color: LIGHT }, line: { color: LIGHT },
    });
    numberCircle(s, i + 1, x + 0.3, cardY + 0.3, 0.55, CORAL);
    s.addText(r.title, {
      x: x + 0.3, y: cardY + 1.05, w: cardW - 0.6, h: 0.95,
      fontFace: "Calibri", fontSize: 18, bold: true, color: NAVY, margin: 0,
    });
    s.addText(r.richBody || r.body, {
      x: x + 0.3, y: cardY + 2.05, w: cardW - 0.6, h: 1.35,
      fontFace: "Calibri", fontSize: 12.5, color: INK, paraSpaceAfter: 3, margin: 0,
    });
  });
}

// ====================================================================
// SLIDE 5: THE DISTRIBUTION SHIFT (THE "AHA" SLIDE)
// ====================================================================
{
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };

  s.addText("What the t-test misses", {
    x: 0.6, y: 0.4, w: 9, h: 0.6,
    fontFace: "Calibri", fontSize: 26, bold: true, color: NAVY, margin: 0,
  });
  s.addText("Community-level advocacy comfort: pre vs post-Summit", {
    x: 0.6, y: 0.95, w: 9, h: 0.35,
    fontFace: "Calibri", fontSize: 14, italic: true, color: MUTED, margin: 0,
  });

  // The bar chart image (already generated in earlier step)
  s.addImage({
    path: "/home/claude/output/fig1_advocacy_distribution.png",
    x: 0.6, y: 1.45, w: 6.0, h: 3.4,
  });

  // Right side: key shift callouts
  s.addText("KEY SHIFTS", {
    x: 6.8, y: 1.5, w: 2.8, h: 0.3,
    fontFace: "Calibri", fontSize: 11, bold: true, color: MUTED, charSpacing: 3, margin: 0,
  });

  const shifts = [
    { cat: "\"Not at all\"", pre: "9%", post: "0%", color: TEAL },
    { cat: "\"Somewhat\"",   pre: "38%", post: "12%", color: TEAL },
    { cat: "\"Very\"",        pre: "25%", post: "58%", color: CORAL },
  ];

  shifts.forEach((sh, i) => {
    const y = 1.9 + i * 0.95;
    s.addText(sh.cat, {
      x: 6.8, y, w: 2.8, h: 0.3,
      fontFace: "Calibri", fontSize: 13, bold: true, color: INK, margin: 0,
    });
    s.addText([
      { text: sh.pre, options: { fontSize: 16, color: MUTED } },
      { text: "  →  ", options: { fontSize: 16, color: MUTED } },
      { text: sh.post, options: { fontSize: 20, bold: true, color: sh.color } },
    ], {
      x: 6.8, y: y + 0.3, w: 2.8, h: 0.5, margin: 0,
    });
  });

  s.addText("Mass moves from low-comfort to high-comfort categories", {
    x: 0.6, y: 4.95, w: 9, h: 0.35,
    fontFace: "Calibri", fontSize: 12, italic: true, color: MUTED, align: "center", margin: 0,
  });
}

// ====================================================================
// SLIDE 6: THE RIGHT TESTS - CHI-SQUARE & FISHER'S EXACT
// ====================================================================
{
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };

  s.addText("Approach 2: Chi-square & Fisher's exact", {
    x: 0.6, y: 0.4, w: 9, h: 0.6,
    fontFace: "Calibri", fontSize: 26, bold: true, color: NAVY, margin: 0,
  });
  s.addText("Tests of distributional change — not mean shift", {
    x: 0.6, y: 0.95, w: 9, h: 0.35,
    fontFace: "Calibri", fontSize: 14, italic: true, color: MUTED, margin: 0,
  });

  // Two result cards
  const cardData = [
    {
      x: 0.6,
      label: "Chi-square test",
      sub: "scipy.stats.chi2_contingency",
      stat: "χ² = 23.2",
      p:   "p < 0.001",
      note: "Tests independence of pre/post and response category",
    },
    {
      x: 5.15,
      label: "Fisher's exact (Monte Carlo)",
      sub: "R: fisher.test(simulate.p.value=TRUE)",
      stat: "B = 10,000",
      p:   "p < 0.001",
      note: "Strict inference when expected cell counts < 5",
    },
  ];

  cardData.forEach((c) => {
    s.addShape(pres.shapes.RECTANGLE, {
      x: c.x, y: 1.55, w: 4.25, h: 3.0, fill: { color: LIGHT }, line: { color: LIGHT },
    });
    s.addText(c.label, {
      x: c.x + 0.3, y: 1.7, w: 3.95, h: 0.35,
      fontFace: "Calibri", fontSize: 14, bold: true, color: NAVY, margin: 0,
    });
    s.addText(c.sub, {
      x: c.x + 0.3, y: 2.05, w: 3.95, h: 0.3,
      fontFace: "Consolas", fontSize: 10, color: MUTED, margin: 0,
    });
    s.addText(c.stat, {
      x: c.x + 0.3, y: 2.5, w: 3.95, h: 0.5,
      fontFace: "Calibri", fontSize: 22, color: INK, margin: 0,
    });
    s.addText(c.p, {
      x: c.x + 0.3, y: 3.05, w: 3.95, h: 0.6,
      fontFace: "Calibri", fontSize: 28, bold: true, color: BLUE, margin: 0,
    });
    s.addText(c.note, {
      x: c.x + 0.3, y: 3.85, w: 3.95, h: 0.55,
      fontFace: "Calibri", fontSize: 11, italic: true, color: MUTED, margin: 0,
    });
  });

  // Bottom takeaway
  s.addText("Both tests agree — distribution shift is real, with a large effect size (Cramer's V).", {
    x: 0.6, y: 4.85, w: 9, h: 0.4,
    fontFace: "Calibri", fontSize: 14, bold: true, color: INK, align: "center", margin: 0,
  });
}

// ====================================================================
// SLIDE 7: STRATIFIED RESULTS
// ====================================================================
{
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };

  s.addText("Where the effect lives", {
    x: 0.6, y: 0.4, w: 9, h: 0.6,
    fontFace: "Calibri", fontSize: 26, bold: true, color: NAVY, margin: 0,
  });
  s.addText("Stratified analyses by role and by topic", {
    x: 0.6, y: 0.95, w: 9, h: 0.35,
    fontFace: "Calibri", fontSize: 14, italic: true, color: MUTED, margin: 0,
  });

  // LEFT: By role
  s.addText("BY ROLE  (advocacy question)", {
    x: 0.6, y: 1.5, w: 4.3, h: 0.3,
    fontFace: "Calibri", fontSize: 11, bold: true, color: MUTED, charSpacing: 2, margin: 0,
  });
  s.addTable(
    [
      [
        { text: "Role",         options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 11 } },
        { text: "p-value",      options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 11, align: "center" } },
        { text: "",             options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 11, align: "center" } },
      ],
      [
        { text: "Resident", options: { fontSize: 12, color: INK, bold: true } },
        { text: "0.002",    options: { fontSize: 12, color: INK, align: "center", bold: true } },
        { text: "★",        options: { fontSize: 14, color: BLUE, align: "center", bold: true } },
      ],
      [
        { text: "Attending",          options: { fontSize: 12, color: INK } },
        { text: "0.088",              options: { fontSize: 12, color: MUTED, align: "center" } },
        { text: "",                   options: { fontSize: 12, color: MUTED, align: "center" } },
      ],
      [
        { text: "Community Partner",  options: { fontSize: 12, color: INK } },
        { text: "0.180",              options: { fontSize: 12, color: MUTED, align: "center" } },
        { text: "",                   options: { fontSize: 12, color: MUTED, align: "center" } },
      ],
      [
        { text: "Other medical prof.", options: { fontSize: 12, color: INK } },
        { text: "0.516",               options: { fontSize: 12, color: MUTED, align: "center" } },
        { text: "",                    options: { fontSize: 12, color: MUTED, align: "center" } },
      ],
    ],
    {
      x: 0.6, y: 1.85, w: 4.3, colW: [2.3, 1.3, 0.7],
      rowH: [0.38, 0.4, 0.4, 0.4, 0.4],
      border: { pt: 1, color: BORDER },
    }
  );
  s.addText("★ significant after p < 0.05", {
    x: 0.6, y: 4.05, w: 4.3, h: 0.3,
    fontFace: "Calibri", fontSize: 10, italic: true, color: MUTED, margin: 0,
  });

  // RIGHT: By topic
  s.addText("BY TOPIC  (binary, FDR-adjusted)", {
    x: 5.15, y: 1.5, w: 4.3, h: 0.3,
    fontFace: "Calibri", fontSize: 11, bold: true, color: MUTED, charSpacing: 2, margin: 0,
  });
  s.addTable(
    [
      [
        { text: "Topic",          options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 11 } },
        { text: "Pre → Post",     options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 11, align: "center" } },
        { text: "",               options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, fontSize: 11, align: "center" } },
      ],
      [
        { text: "Household Income", options: { fontSize: 11, color: INK, bold: true } },
        { text: "27% → 56%",        options: { fontSize: 11, color: INK, align: "center", bold: true } },
        { text: "★",                options: { fontSize: 14, color: BLUE, align: "center", bold: true } },
      ],
      [
        { text: "Legal Status",     options: { fontSize: 11, color: INK, bold: true } },
        { text: "27% → 58%",        options: { fontSize: 11, color: INK, align: "center", bold: true } },
        { text: "★",                options: { fontSize: 14, color: BLUE, align: "center", bold: true } },
      ],
      [
        { text: "Mental Health",    options: { fontSize: 11, color: INK, bold: true } },
        { text: "48% → 77%",        options: { fontSize: 11, color: INK, align: "center", bold: true } },
        { text: "★",                options: { fontSize: 14, color: BLUE, align: "center", bold: true } },
      ],
      [
        { text: "Immigration Journey", options: { fontSize: 11, color: INK } },
        { text: "43% → 65%",           options: { fontSize: 11, color: MUTED, align: "center" } },
        { text: "",                    options: { fontSize: 11, color: MUTED, align: "center" } },
      ],
    ],
    {
      x: 5.15, y: 1.85, w: 4.3, colW: [2.3, 1.3, 0.7],
      rowH: [0.38, 0.4, 0.4, 0.4, 0.4],
      border: { pt: 1, color: BORDER },
    }
  );
  s.addText("\"% high engagement / comfort\"  (Often+Always vs Very+Extremely)", {
    x: 5.15, y: 4.05, w: 4.3, h: 0.3,
    fontFace: "Calibri", fontSize: 10, italic: true, color: MUTED, margin: 0,
  });

  // Bottom takeaway
  s.addText("Effect concentrated in residents and on legal/financial/mental-health topics — consistent with the Summit's curriculum focus.", {
    x: 0.6, y: 4.7, w: 9, h: 0.7,
    fontFace: "Calibri", fontSize: 13, italic: true, color: INK, align: "center", margin: 0,
  });
}

// ====================================================================
// SLIDE 8: LIMITATIONS & TAKEAWAY
// ====================================================================
{
  const s = pres.addSlide();
  s.background = { color: "FFFFFF" };

  s.addText("Limitations & key takeaway", {
    x: 0.6, y: 0.4, w: 9, h: 0.6,
    fontFace: "Calibri", fontSize: 26, bold: true, color: NAVY, margin: 0,
  });

  // Three limitations (left side)
  s.addText("LIMITATIONS", {
    x: 0.6, y: 1.2, w: 5.0, h: 0.3,
    fontFace: "Calibri", fontSize: 11, bold: true, color: MUTED, charSpacing: 2, margin: 0,
  });

  const limits = [
    {
      h: "Scale mismatch",
      b: "Pre asks frequency (Never→Always); post asks comfort (Not at all→Extremely). Comparable only on the advocacy question or via binary collapse.",
    },
    {
      h: "Unpaired samples",
      b: "Pre (n=85) and post (n=49) are not the same individuals. The brief referenced 28 paired participants, but anonymous collection left no IDs to link them — treated as independent per advisor guidance.",
    },
    {
      h: "Small post-summit n in subgroups",
      b: "Attending, Community Partner, and Other-medical strata are too small to detect modest effects.",
    },
  ];

  limits.forEach((l, i) => {
    const y = 1.55 + i * 1.1;
    numberCircle(s, i + 1, 0.6, y + 0.05, 0.4, NAVY);
    s.addText(l.h, {
      x: 1.15, y, w: 4.4, h: 0.35,
      fontFace: "Calibri", fontSize: 14, bold: true, color: INK, margin: 0,
    });
    s.addText(l.b, {
      x: 1.15, y: y + 0.35, w: 4.4, h: 0.7,
      fontFace: "Calibri", fontSize: 11.5, color: MUTED, margin: 0,
    });
  });

  // Right: key takeaway callout
  s.addShape(pres.shapes.RECTANGLE, {
    x: 6.0, y: 1.2, w: 3.6, h: 3.7, fill: { color: NAVY }, line: { color: NAVY },
  });
  s.addText("KEY TAKEAWAY", {
    x: 6.2, y: 1.45, w: 3.2, h: 0.3,
    fontFace: "Calibri", fontSize: 11, bold: true, color: "CADCFC", charSpacing: 3, margin: 0,
  });
  s.addText("Test selection is the hard part.", {
    x: 6.2, y: 1.95, w: 3.2, h: 1.2,
    fontFace: "Calibri", fontSize: 22, bold: true, color: "FFFFFF", margin: 0,
  });
  s.addText(
    "Once the right test is chosen, execution is a one-line function call. " +
    "Choosing requires asking whether the data are continuous or categorical, " +
    "paired or unpaired, and what question the test actually answers.",
    {
      x: 6.2, y: 3.2, w: 3.2, h: 1.55,
      fontFace: "Calibri", fontSize: 12, color: "CADCFC", italic: true, margin: 0,
    }
  );

  // Footer
  s.addText("Pablo Leyva  ·  MATH 463 Case Study  ·  Spring 2026", {
    x: 0.6, y: 5.1, w: 9, h: 0.3,
    fontFace: "Calibri", fontSize: 10, color: MUTED, align: "center", margin: 0,
  });
}

// ====================================================================
// WRITE FILE
// ====================================================================
pres.writeFile({ fileName: "Summit_Case_Study_Slides.pptx" })
  .then((fn) => console.log("Wrote:", fn));

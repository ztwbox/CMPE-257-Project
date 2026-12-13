import fs from "node:fs/promises";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const OUT = "C:/Users/wanch/Desktop/HippoRAG/presentation/output";
await fs.mkdir(OUT, { recursive: true });

const W = 1280;
const H = 720;
const C = {
  ink: "#172033",
  muted: "#526079",
  light: "#F6F8FC",
  white: "#FFFFFF",
  navy: "#19345D",
  teal: "#0F8B8D",
  cyan: "#70C8C9",
  gold: "#E5A83B",
  coral: "#D9685D",
  line: "#D9E0EA",
  green: "#4F9B76",
};
const FONT = "Aptos";

const deck = Presentation.create({ slideSize: { width: W, height: H } });

function box(slide, x, y, w, h, fill = "none", radius = "rounded-xl", lineFill = "none") {
  return slide.shapes.add({
    geometry: radius === "none" ? "rect" : "roundRect",
    position: { left: x, top: y, width: w, height: h },
    fill,
    line: { style: "solid", fill: lineFill, width: lineFill === "none" ? 0 : 1 },
    borderRadius: radius === "none" ? undefined : radius,
  });
}

function text(slide, value, x, y, w, h, style = {}) {
  const shape = slide.shapes.add({
    geometry: "textbox",
    position: { left: x, top: y, width: w, height: h },
    fill: "none",
    line: { style: "solid", fill: "none", width: 0 },
  });
  shape.text = value;
  shape.text.style = {
    fontFamily: FONT,
    fontSize: style.fontSize ?? "18pt",
    color: style.color ?? C.ink,
    bold: style.bold ?? false,
    italic: style.italic ?? false,
    align: style.align ?? "left",
  };
  return shape;
}

function line(slide, x1, y1, x2, y2, color = C.line, width = 2) {
  const left = Math.min(x1, x2);
  const top = Math.min(y1, y2);
  const lineWidth = Math.abs(x2 - x1);
  const lineHeight = Math.abs(y2 - y1);
  return slide.shapes.add({
    geometry: "line",
    position: { left, top, width: lineWidth, height: lineHeight },
    line: { style: "solid", fill: color, width },
    fill: "none",
  });
}

function title(slide, kicker, heading, sub = "") {
  text(slide, kicker.toUpperCase(), 64, 34, 360, 24, { fontSize: "11pt", bold: true, color: C.teal });
  text(slide, heading, 64, 68, 1130, 58, { fontSize: "28pt", bold: true, color: C.navy });
  if (sub) text(slide, sub, 66, 126, 1120, 34, { fontSize: "14pt", color: C.muted });
  line(slide, 64, 168, 1216, 168, C.line, 1);
}

function footer(slide, label = "Course project | HippoRAG 2") {
  line(slide, 64, 676, 1216, 676, C.line, 1);
  text(slide, label, 66, 686, 600, 18, { fontSize: "9pt", color: C.muted });
}

function note(slide, value) {
  slide.speakerNotes.text = value;
}

function pill(slide, value, x, y, w, fill, color = C.white) {
  box(slide, x, y, w, 32, fill, "rounded-full");
  text(slide, value, x, y + 5, w, 22, { fontSize: "10pt", bold: true, color, align: "center" });
}

// 1. Cover
{
  const s = deck.slides.add();
  s.background.fill = C.navy;
  box(s, 820, 0, 460, 720, C.teal, "none");
  box(s, 860, 92, 280, 280, C.navy, "rounded-full", C.cyan);
  box(s, 902, 134, 196, 196, C.teal, "rounded-full", C.cyan);
  box(s, 948, 180, 104, 104, C.gold, "rounded-full");
  line(s, 1000, 232, 1184, 96, C.cyan, 4);
  line(s, 1000, 232, 1184, 368, C.cyan, 4);
  line(s, 1000, 232, 1184, 540, C.cyan, 4);
  text(s, "COURSE PRESENTATION", 74, 74, 420, 28, { fontSize: "12pt", bold: true, color: C.cyan });
  text(s, "Graph-Enhanced Retrieval-Augmented Generation for Multi-Hop Question Answering", 74, 148, 690, 210, { fontSize: "34pt", bold: true, color: C.white });
  text(s, "RAG foundations, HippoRAG 2, and project optimizations", 78, 390, 620, 48, { fontSize: "18pt", color: "#D9E8F6" });
  text(s, "Based on the HippoRAG 2 research paper and local 100-question evaluations", 78, 620, 650, 28, { fontSize: "11pt", color: "#B8CCE3" });
  note(s, "Sources: supplied paper, From RAG to Memory: Non-Parametric Continual Learning for Large Language Models; local HippoRAG project experiments.");
}

// 2. RAG basics + one example
{
  const s = deck.slides.add();
  s.background.fill = C.light;
  title(s, "01 | Foundations", "What is retrieval-augmented generation?", "RAG connects a language model to an external knowledge store at answer time.");
  const y = 205;
  const cardW = 250;
  const cardH = 155;
  box(s, 80, y, cardW, cardH, C.white, "rounded-2xl", C.line);
  text(s, "1", 105, y + 20, 54, 52, { fontSize: "28pt", bold: true, color: C.teal });
  text(s, "Retrieve", 166, y + 24, 130, 30, { fontSize: "19pt", bold: true, color: C.navy });
  text(s, "Find passages that match the question.", 105, y + 82, 190, 48, { fontSize: "14pt", color: C.muted });
  text(s, "+", 350, y + 50, 52, 60, { fontSize: "30pt", bold: true, color: C.gold, align: "center" });
  box(s, 420, y, cardW, cardH, C.white, "rounded-2xl", C.line);
  text(s, "2", 445, y + 20, 54, 52, { fontSize: "28pt", bold: true, color: C.teal });
  text(s, "Augment", 506, y + 24, 150, 30, { fontSize: "19pt", bold: true, color: C.navy });
  text(s, "Place evidence in the model prompt.", 445, y + 82, 190, 48, { fontSize: "14pt", color: C.muted });
  text(s, "+", 690, y + 50, 52, 60, { fontSize: "30pt", bold: true, color: C.gold, align: "center" });
  box(s, 760, y, cardW, cardH, C.white, "rounded-2xl", C.line);
  text(s, "3", 785, y + 20, 54, 52, { fontSize: "28pt", bold: true, color: C.teal });
  text(s, "Generate", 846, y + 24, 150, 30, { fontSize: "19pt", bold: true, color: C.navy });
  text(s, "Produce an evidence-grounded answer.", 785, y + 82, 190, 48, { fontSize: "14pt", color: C.muted });
  box(s, 80, 420, 930, 150, "#F5F8FC", "rounded-2xl", C.line);
  pill(s, "Example | Fresh information", 108, 448, 250, C.teal);
  text(s, "Question", 108, 496, 120, 22, { fontSize: "11pt", bold: true, color: C.muted });
  text(s, "What changed in the latest company policy?", 230, 492, 700, 30, { fontSize: "17pt", bold: true, color: C.navy });
  text(s, "RAG retrieves the current policy document before the model answers.", 108, 534, 760, 28, { fontSize: "14pt", color: C.muted });
  footer(s);
  note(s, "Research grounding: the paper describes RAG as a non-parametric way to introduce new information without changing an LLM's parametric representation.");
}

// 4. Bottleneck evolution
{
  const s = deck.slides.add();
  s.background.fill = C.light;
  title(s, "02 | The bottleneck", "Why vector-only retrieval struggles with multi-hop questions", "Similarity search is strong at finding related text, but weak at composing a path across facts.");
  const xs = [90, 360, 630, 900];
  const labels = ["Vector RAG", "Reranking", "Graph-augmented RAG", "HippoRAG 2"];
  const desc = [
    "Independent chunks\nStrong semantic match\nWeak explicit links",
    "Better ordering\nStill passage-centric\nLimited association",
    "Entities and relations\nGlobal structure\nMay add summary noise",
    "Passages + triples\nPPR association\nLLM recognition filter",
  ];
  const fills = ["#DCEAF7", "#E8F1F6", "#E6F5F2", "#FFF1D8"];
  for (let i = 0; i < xs.length; i++) {
    box(s, xs[i], 250, 220, 190, fills[i], "rounded-2xl", C.line);
    text(s, labels[i], xs[i] + 18, 272, 185, 32, { fontSize: "17pt", bold: true, color: C.navy, align: "center" });
    text(s, desc[i], xs[i] + 24, 330, 172, 82, { fontSize: "14pt", color: C.ink, align: "center" });
    if (i < xs.length - 1) text(s, "→", xs[i] + 230, 322, 50, 40, { fontSize: "24pt", bold: true, color: C.gold, align: "center" });
  }
  box(s, 150, 500, 920, 92, C.navy, "rounded-2xl");
  text(s, "The RAG bottleneck", 180, 522, 230, 28, { fontSize: "16pt", bold: true, color: C.cyan });
  text(s, "Retrieval must select evidence and preserve the relationships needed for the answer.", 430, 518, 590, 40, { fontSize: "17pt", color: C.white });
  footer(s);
  note(s, "Paper grounding: the paper identifies associativity and sense-making as gaps in simple vector retrieval and positions HippoRAG 2 as a structure-augmented approach.");
}

// 5. HippoRAG overview
{
  const s = deck.slides.add();
  s.background.fill = C.white;
  title(s, "03 | HippoRAG", "HippoRAG treats retrieval as long-term memory", "The original framework maps LLM, graph, and encoder components to complementary memory functions.");
  box(s, 90, 236, 300, 220, "#EAF4FF", "rounded-2xl", C.line);
  text(s, "Artificial neocortex", 122, 268, 240, 30, { fontSize: "20pt", bold: true, color: C.navy, align: "center" });
  text(s, "LLM\nExtracts entities and OpenIE triples\nReads the final context", 124, 336, 232, 90, { fontSize: "15pt", color: C.ink, align: "center" });
  box(s, 490, 236, 300, 220, "#E8F5F4", "rounded-2xl", C.line);
  text(s, "Artificial hippocampus", 522, 268, 240, 30, { fontSize: "20pt", bold: true, color: C.navy, align: "center" });
  text(s, "Knowledge graph + PPR\nSpreads activation across related facts\nSupports multi-hop association", 524, 336, 232, 90, { fontSize: "15pt", color: C.ink, align: "center" });
  box(s, 890, 236, 300, 220, "#FFF5DF", "rounded-2xl", C.line);
  text(s, "Retrieval encoder", 922, 268, 240, 30, { fontSize: "20pt", bold: true, color: C.navy, align: "center" });
  text(s, "Embeddings\nLinks phrases and synonyms\nConnects query to memory", 924, 336, 232, 90, { fontSize: "15pt", color: C.ink, align: "center" });
  text(s, "↔", 410, 320, 80, 60, { fontSize: "30pt", bold: true, color: C.gold, align: "center" });
  text(s, "↔", 810, 320, 80, 60, { fontSize: "30pt", bold: true, color: C.gold, align: "center" });
  text(s, "Core idea: use graph propagation to recall connected evidence, then let the LLM answer from the retrieved passages.", 170, 528, 940, 48, { fontSize: "18pt", bold: true, color: C.navy, align: "center" });
  footer(s);
  note(s, "Paper grounding: Section 3.1 describes the LLM as artificial neocortex, KG and PPR as artificial hippocampus, and retrieval encoder as the linking component.");
}

// 6. Original pipeline
{
  const s = deck.slides.add();
  s.background.fill = C.light;
  title(s, "03 | HippoRAG", "HippoRAG step by step", "Offline indexing builds the memory; online retrieval activates the relevant neighborhood.");
  text(s, "OFFLINE INDEXING", 86, 214, 300, 24, { fontSize: "12pt", bold: true, color: C.teal });
  const off = [
    ["1", "Passages", "Corpus documents"],
    ["2", "OpenIE", "LLM extracts triples"],
    ["3", "Graph", "Entities and relations"],
    ["4", "Synonyms", "Embedding links"],
  ];
  off.forEach((item, i) => {
    const x = 80 + i * 280;
    box(s, x, 258, 220, 120, C.white, "rounded-2xl", C.line);
    text(s, item[0], x + 18, 276, 34, 40, { fontSize: "22pt", bold: true, color: C.gold });
    text(s, item[1], x + 62, 278, 142, 28, { fontSize: "17pt", bold: true, color: C.navy });
    text(s, item[2], x + 62, 319, 142, 36, { fontSize: "12pt", color: C.muted });
    if (i < off.length - 1) text(s, "→", x + 226, 294, 44, 34, { fontSize: "22pt", color: C.teal, align: "center" });
  });
  text(s, "ONLINE RETRIEVAL", 86, 428, 300, 24, { fontSize: "12pt", bold: true, color: C.teal });
  const on = [
    ["1", "Query", "Extract/link entities"],
    ["2", "Seeds", "Select graph nodes"],
    ["3", "PPR", "Propagate activation"],
    ["4", "QA", "Read top passages"],
  ];
  on.forEach((item, i) => {
    const x = 80 + i * 280;
    box(s, x, 472, 220, 120, "#E8F5F4", "rounded-2xl", C.line);
    text(s, item[0], x + 18, 490, 34, 40, { fontSize: "22pt", bold: true, color: C.teal });
    text(s, item[1], x + 62, 492, 142, 28, { fontSize: "17pt", bold: true, color: C.navy });
    text(s, item[2], x + 62, 533, 142, 36, { fontSize: "12pt", color: C.muted });
    if (i < on.length - 1) text(s, "→", x + 226, 508, 44, 34, { fontSize: "22pt", color: C.teal, align: "center" });
  });
  footer(s);
  note(s, "Paper grounding: HippoRAG uses LLM OpenIE, synonym detection, seed nodes, Personalized PageRank, and downstream QA.");
}

// 7. HippoRAG2 improvements
{
  const s = deck.slides.add();
  s.background.fill = C.white;
  title(s, "04 | HippoRAG 2", "What HippoRAG 2 changed", "The upgrade keeps the graph, but makes context and online filtering first-class parts of retrieval.");
  const cols = [80, 440, 800];
  const heads = ["Dense-sparse integration", "Deeper contextualization", "Recognition memory"];
  const bodies = [
    "Adds passage nodes and contains edges. Concepts stay compact while passages preserve context.",
    "Matches the full query to triples, rather than relying only on named entities or isolated nodes.",
    "Uses an LLM to filter top-ranked triples before PPR selects graph seeds.",
  ];
  const accents = [C.teal, C.gold, C.coral];
  cols.forEach((x, i) => {
    box(s, x, 250, 300, 250, C.light, "rounded-2xl", C.line);
    box(s, x, 250, 300, 12, accents[i], "rounded-xl");
    text(s, heads[i], x + 24, 290, 252, 58, { fontSize: "19pt", bold: true, color: C.navy, align: "center" });
    text(s, bodies[i], x + 28, 382, 244, 92, { fontSize: "15pt", color: C.muted, align: "center" });
  });
  box(s, 170, 548, 940, 68, C.navy, "rounded-2xl");
  text(s, "Result: broader context + better seed selection + graph-based multi-hop recall", 195, 568, 890, 30, { fontSize: "18pt", bold: true, color: C.white, align: "center" });
  footer(s);
  note(s, "Paper grounding: Sections 3.2-3.5. The paper reports that passage nodes, query-to-triple linking, and recognition memory improve robustness across factual, sense-making, and associative tasks.");
}

// 8. Research paper results
{
  const s = deck.slides.add();
  s.background.fill = C.light;
  title(s, "04 | Research results", "Does HippoRAG 2 actually work?", "The paper reports stronger answer quality and retrieval recall than the original HippoRAG across three multi-hop QA benchmarks.");
  box(s, 72, 205, 700, 365, C.white, "rounded-2xl", C.line);
  pill(s, "Published paper | GPT-4o-mini", 102, 232, 250, C.teal);
  text(s, "QA results: Exact Match / Token F1", 102, 286, 360, 26, { fontSize: "15pt", bold: true, color: C.navy });
  const paperRows = [
    ["Dataset", "HippoRAG", "HippoRAG 2"],
    ["MuSiQue", "24.0 / 35.9", "35.0 / 49.3"],
    ["2Wiki", "59.4 / 67.3", "60.5 / 69.7"],
    ["HotpotQA", "46.3 / 60.0", "56.3 / 71.1"],
  ];
  paperRows.forEach((row, i) => {
    const yy = 330 + i * 48;
    if (i === 0) box(s, 96, yy - 6, 630, 38, C.navy, "none");
    if (i > 0 && i % 2 === 0) box(s, 96, yy - 6, 630, 38, "#F5F8FC", "none");
    text(s, row[0], 112, yy, 170, 24, { fontSize: i === 0 ? "12pt" : "13pt", bold: true, color: i === 0 ? C.white : C.ink });
    text(s, row[1], 350, yy, 170, 24, { fontSize: i === 0 ? "12pt" : "13pt", bold: i === 0, color: i === 0 ? C.white : C.muted });
    text(s, row[2], 550, yy, 170, 24, { fontSize: i === 0 ? "12pt" : "13pt", bold: true, color: i === 0 ? C.white : C.teal });
  });
  text(s, "Paper result: HippoRAG 2 improves both answer correctness and answer overlap.", 102, 522, 620, 28, { fontSize: "13pt", color: C.muted });
  box(s, 810, 205, 398, 365, "#FFF8E9", "rounded-2xl", C.line);
  pill(s, "Passage retrieval | Recall@5", 840, 232, 250, C.gold, C.ink);
  text(s, "HippoRAG 2", 840, 292, 190, 28, { fontSize: "18pt", bold: true, color: C.navy });
  const recallRows = [
    ["MuSiQue", "74.2"],
    ["2Wiki", "90.2"],
    ["HotpotQA", "95.7"],
  ];
  recallRows.forEach((row, i) => {
    const yy = 348 + i * 48;
    text(s, row[0], 842, yy, 170, 24, { fontSize: "15pt", bold: true, color: C.ink });
    text(s, row[1], 1050, yy, 100, 24, { fontSize: "15pt", bold: true, color: C.teal, align: "right" });
  });
  box(s, 840, 500, 338, 42, C.navy, "rounded-xl");
  text(s, "Strong passage recall", 855, 511, 308, 20, { fontSize: "12pt", bold: true, color: C.white, align: "center" });
  footer(s, "Source: supplied research paper | GPT-4o-mini results");
  note(s, "Source: supplied paper, From RAG to Memory: Non-Parametric Continual Learning for Large Language Models. Table 8 reports QA EM/F1; Table 9 reports HippoRAG 2 passage Recall@5. These are paper results, separate from the course-project experiments.");
}

// 8. HippoRAG2 pipeline
{
  const s = deck.slides.add();
  s.background.fill = C.light;
  title(s, "04 | HippoRAG 2", "HippoRAG 2 online retrieval", "The query activates both dense passage evidence and sparse graph structure.");
  const nodes = [
    ["Question", 90, 270, C.navy],
    ["Query-to-triple\nembedding", 330, 240, C.teal],
    ["Recognition\nmemory filter", 570, 240, C.coral],
    ["PPR graph\nsearch", 810, 240, C.gold],
    ["Top passages\nfor QA", 1050, 270, C.navy],
  ];
  nodes.forEach(([label, x, y, fill], i) => {
    box(s, x, y, 160, 120, fill, "rounded-2xl");
    text(s, label, x + 12, y + 36, 136, 56, { fontSize: "16pt", bold: true, color: C.white, align: "center" });
    if (i < nodes.length - 1) text(s, "→", x + 168, y + 42, 62, 36, { fontSize: "26pt", bold: true, color: C.muted, align: "center" });
  });
  box(s, 220, 470, 840, 105, C.white, "rounded-2xl", C.line);
  text(s, "Passage nodes", 260, 492, 170, 28, { fontSize: "16pt", bold: true, color: C.teal });
  text(s, "All passages also contribute dense similarity seeds, so PPR can recover context that entity-only linking would miss.", 450, 489, 560, 48, { fontSize: "15pt", color: C.ink });
  footer(s);
  note(s, "Paper grounding: Figure 2 and Sections 3.3-3.5. The paper describes query-to-triple retrieval, LLM triple filtering, phrase and passage seeds, and PPR passage ranking.");
}

// 9. Project changes
{
  const s = deck.slides.add();
  s.background.fill = C.white;
  title(s, "05 | This project", "Two optimizations to HippoRAG 2", "Both changes target retrieval quality or retrieval cost while preserving the core graph pipeline.");
  box(s, 90, 230, 500, 320, "#E8F5F4", "rounded-2xl", C.line);
  pill(s, "Optimization 1", 120, 256, 150, C.teal);
  text(s, "Node specificity modes", 120, 314, 410, 40, { fontSize: "24pt", bold: true, color: C.navy });
  text(s, "Issue", 120, 388, 80, 24, { fontSize: "12pt", bold: true, color: C.teal });
  text(s, "Highly common nodes can dominate PPR even when they are weak evidence.", 200, 382, 330, 48, { fontSize: "15pt", color: C.ink });
  text(s, "Change", 120, 462, 80, 24, { fontSize: "12pt", bold: true, color: C.teal });
  text(s, "Compare inverse, log, and power smoothing of node frequency.", 200, 456, 330, 48, { fontSize: "15pt", color: C.ink });
  box(s, 690, 230, 500, 320, "#FFF1EA", "rounded-2xl", C.line);
  pill(s, "Optimization 2", 720, 256, 150, C.coral);
  text(s, "Recognition gate threshold", 720, 314, 430, 40, { fontSize: "24pt", bold: true, color: C.navy });
  text(s, "Issue", 720, 388, 80, 24, { fontSize: "12pt", bold: true, color: C.coral });
  text(s, "LLM triple filtering is expensive for queries that already have high-confidence matches.", 800, 382, 330, 48, { fontSize: "15pt", color: C.ink });
  text(s, "Change", 720, 462, 80, 24, { fontSize: "12pt", bold: true, color: C.coral });
  text(s, "Skip recognition filtering when max cosine similarity clears a threshold.", 800, 456, 330, 48, { fontSize: "15pt", color: C.ink });
  footer(s);
  note(s, "Project implementation: src/hipporag/HippoRAG.py and src/hipporag/utils/config_utils.py. The node-specificity modes are project changes; the gate threshold extends the paper's recognition-memory stage.");
}

// 10. Specificity + gate details
{
  const s = deck.slides.add();
  s.background.fill = C.light;
  title(s, "05 | This project", "How the two changes work", "The experiments keep the same LLM, embedding model, seed, top-k, and dataset samples.");
  box(s, 80, 225, 530, 330, C.white, "rounded-2xl", C.line);
  text(s, "Node specificity", 112, 252, 250, 32, { fontSize: "21pt", bold: true, color: C.navy });
  text(s, "PPR seed weight = base score × specificity factor", 112, 306, 420, 30, { fontSize: "16pt", color: C.teal });
  text(s, "inverse: 1 / N\nlog: 1 / log(1 + N)\npower: 1 / N^α", 130, 372, 260, 112, { fontSize: "18pt", color: C.ink });
  text(s, "N = node frequency in the graph\nα = 0.3 in the project tests", 112, 505, 400, 40, { fontSize: "13pt", color: C.muted });
  box(s, 670, 225, 530, 330, C.white, "rounded-2xl", C.line);
  text(s, "Recognition gate", 702, 252, 260, 32, { fontSize: "21pt", bold: true, color: C.navy });
  text(s, "max cosine similarity ≥ threshold", 702, 306, 420, 30, { fontSize: "16pt", color: C.coral });
  text(s, "High confidence", 720, 370, 180, 26, { fontSize: "16pt", bold: true, color: C.green });
  text(s, "Skip LLM triple filter\nUse the retrieved triples", 930, 364, 220, 54, { fontSize: "15pt", color: C.ink });
  line(s, 850, 420, 1030, 420, C.line, 3);
  text(s, "Low confidence", 720, 455, 180, 26, { fontSize: "16pt", bold: true, color: C.coral });
  text(s, "Run recognition memory\nFilter triples before PPR", 930, 449, 220, 54, { fontSize: "15pt", color: C.ink });
  footer(s);
  note(s, "Project evaluation settings: gpt-4o-mini, text-embedding-3-small, seed 42, temperature 0, retrieval_top_k 200, qa_top_k 5, gate threshold 0.62 unless otherwise noted.");
}

// 11. Experiment setup
{
  const s = deck.slides.add();
  s.background.fill = C.white;
  title(s, "06 | Evaluation", "Local experiment design", "A controlled comparison across three multi-hop QA datasets.");
  const rows = [
    ["Datasets", "MuSiQue-100, 2WikiMultihopQA-100, HotpotQA-100"],
    ["Systems", "Standard RAG; HippoRAG2 inverse + gate OFF; HippoRAG2 log + gate ON"],
    ["LLM", "gpt-4o-mini, temperature 0, seed 42"],
    ["Retriever", "text-embedding-3-small"],
    ["Metrics", "Exact Match, token F1, passage Recall@5, gate pass/skip rate"],
    ["Indexing", "Separate persistent indexes per dataset and system; reused for variants"],
  ];
  rows.forEach((r, i) => {
    const y = 218 + i * 64;
    box(s, 90, y, 230, 52, i % 2 === 0 ? "#E8F5F4" : "#F6F8FC", "none");
    box(s, 320, y, 860, 52, i % 2 === 0 ? "#F6FBFB" : C.white, "none");
    text(s, r[0], 110, y + 12, 190, 24, { fontSize: "14pt", bold: true, color: C.navy });
    text(s, r[1], 342, y + 12, 820, 24, { fontSize: "14pt", color: C.ink });
  });
  footer(s);
  note(s, "Project results come from the local experiment runner experiments/run_musique_comparison.py and the separate threshold test. Results use 100 samples per dataset and should be interpreted as course-project measurements, not the paper's full benchmark protocol.");
}

// 12. Results
{
  const s = deck.slides.add();
  s.background.fill = C.light;
  title(s, "06 | Evaluation", "Results across three datasets", "HippoRAG2 improves the local multi-hop QA scores over the dense baseline in every dataset.");
  const x0 = 72, y0 = 210;
  const widths = [270, 145, 145, 145, 170];
  const heads = ["System", "EM", "F1", "Recall@5", "Gate pass/skip"];
  let x = x0;
  heads.forEach((h, i) => { box(s, x, y0, widths[i], 48, C.navy, "none"); text(s, h, x + 8, y0 + 12, widths[i] - 16, 24, { fontSize: "13pt", bold: true, color: C.white, align: i === 0 ? "left" : "center" }); x += widths[i]; });
  const data = [
    ["MuSiQue | Standard RAG", "0.460", "0.562", "0.773", "N/A"],
    ["MuSiQue | HippoRAG2 inverse", "0.500", "0.614", "0.795", "OFF"],
    ["MuSiQue | HippoRAG2 log", "0.510", "0.622", "0.806", "18%"],
    ["2Wiki | Standard RAG", "0.470", "0.524", "0.753", "N/A"],
    ["2Wiki | HippoRAG2 inverse", "0.590", "0.663", "0.938", "OFF"],
    ["2Wiki | HippoRAG2 log", "0.590", "0.669", "0.935", "27%"],
    ["HotpotQA | Standard RAG", "0.600", "0.759", "0.970", "N/A"],
    ["HotpotQA | HippoRAG2 inverse", "0.610", "0.766", "0.990", "OFF"],
    ["HotpotQA | HippoRAG2 log", "0.620", "0.769", "0.985", "49%"],
  ];
  data.forEach((r, i) => {
    let xx = x0;
    const fill = i % 3 === 2 ? "#E8F5F4" : C.white;
    r.forEach((v, j) => { box(s, xx, y0 + 48 + i * 38, widths[j], 38, fill, "none"); text(s, v, xx + 8, y0 + 57 + i * 38, widths[j] - 16, 20, { fontSize: "11pt", bold: j === 0 || (j === 4 && i % 3 === 2), color: j === 4 && i % 3 === 2 ? C.coral : C.ink, align: j === 0 ? "left" : "center" }); xx += widths[j]; });
  });
  box(s, 80, 620, 1120, 38, C.navy, "rounded-xl");
  text(s, "Best local result: HotpotQA log + gate ON | EM 0.620 | F1 0.769 | Recall@5 0.985", 100, 628, 1080, 22, { fontSize: "13pt", bold: true, color: C.white, align: "center" });
  footer(s, "Course project results | N = 100 per dataset | threshold = 0.62");
  note(s, "Source: local experiment outputs reported in this project conversation. MuSiQue: Standard 0.460/0.562/0.773; inverse 0.500/0.614/0.795; log 0.510/0.622/0.806. 2Wiki: 0.470/0.524/0.753; 0.590/0.663/0.938; 0.590/0.669/0.935. HotpotQA: 0.600/0.759/0.970; 0.610/0.766/0.990; 0.620/0.769/0.985. Gate pass/skip rates are 18%, 27%, and 49% for the log variants.");
}

// 13. Takeaways and references
{
  const s = deck.slides.add();
  s.background.fill = C.navy;
  text(s, "TAKEAWAYS", 72, 54, 200, 28, { fontSize: "12pt", bold: true, color: C.cyan });
  text(s, "What this project shows", 72, 98, 720, 54, { fontSize: "30pt", bold: true, color: C.white });
  const takeaways = [
    "Graph structure helps multi-hop retrieval preserve relationships between facts.",
    "HippoRAG2's passage nodes, query-to-triple linking, and recognition memory address context loss and noisy seeds.",
    "Node specificity and threshold gating are practical knobs for balancing ranking quality and retrieval cost.",
    "The local 100-question tests favor HippoRAG2, but larger repeated runs are needed before claiming statistical significance.",
  ];
  takeaways.forEach((v, i) => {
    const y = 210 + i * 82;
    text(s, String(i + 1), 82, y, 46, 40, { fontSize: "22pt", bold: true, color: C.gold });
    text(s, v, 150, y + 2, 980, 54, { fontSize: "17pt", color: "#E6EEF8" });
  });
  line(s, 72, 570, 1200, 570, "#46658E", 1);
  text(s, "References", 74, 592, 130, 24, { fontSize: "12pt", bold: true, color: C.cyan });
  text(s, "Jiménez Gutiérrez et al., From RAG to Memory: Non-Parametric Continual Learning for Large Language Models, ICML 2025.\nHippoRAG project README and local experiment scripts.", 220, 588, 900, 46, { fontSize: "11pt", color: "#B8CCE3" });
  note(s, "Primary source: C:/Users/wanch/Downloads/14527_From_RAG_to_Memory_Non_P.pdf. Project source: C:/Users/wanch/Desktop/HippoRAG.");
}

const pptx = await PresentationFile.exportPptx(deck);
await pptx.save(`${OUT}/hipporag_course_presentation_updated.pptx`);
for (let i = 0; i < deck.slides.items.length; i++) {
  const png = await deck.export({ slide: deck.slides.items[i], format: "png", scale: 1 });
  await fs.writeFile(`${OUT}/slide-${String(i + 1).padStart(2, "0")}.png`, new Uint8Array(await png.arrayBuffer()));
}
console.log(`${OUT}/hipporag_course_presentation_updated.pptx`);

# Northstar: GraphRAG vs. vector RAG · Five-minute demo

**Before recording:** Open the tabs below in order. Use the saved notebook outputs; you don’t need to run any cells, start LM Studio or open a terminal. Zoom in until the output is easy to read. Keep these notes off-screen. Read only the **Say** lines aloud. Pause briefly at each **Do** cue.

| Tab | Open | Position before recording |
|---|---|---|
| 1 | [README](../README.md) | Title and opening question |
| 2 | [Interactive graph](../results/knowledge_graph.html) | Open locally in a browser. Practice hovering over a relationship to show its source. |
| 3 | [01 · Knowledge graph](../notebooks/01_knowledge_graph.ipynb) | Block **[3]** · `Navigation: Uma` → `09:04 Uma` |
| 4 | [02 · Vector RAG](../notebooks/02_vector_rag.ipynb) | Block **[4]** · `Rank  Cosine` → `Recall@5: 100%` |
| 5 | [03 · GraphRAG](../notebooks/03_graph_rag.ipynb) | Block **[3]** · `18 candidates` → first two documents |
| 6 | [04 · Evaluation](../notebooks/04_evaluation.ipynb) | Blocks **[5]** and **[6]** · `Answer points` → Q3 and Q4 rows |

Point to the **output below the code**. If GitHub hides the block numbers, use ⌘F to find the quoted text.

## 0:00–0:30 · Introduce Project 3 and your use case

**Do:** Show the README title.

**Say:** “For Project 3, I built two RAG pipelines: vector RAG and GraphRAG. I adapted the project to my own use case: helping software engineers answer questions about infrastructure and understand why their team made certain decisions.”

**Do:** Point to the opening question in the README.

**Say:** “I tested both pipelines on ten questions about Northstar, a fictional software company. Here’s one example: Who recommended limiting Forge to 40 workers, and why?”

## 0:30–1:20 · Show what the graph adds

**Do:** Switch to the interactive graph. Show the whole network, then hover over one relationship long enough for its source ID to appear.

**Say:** “I created 25 mocked sources, including wiki pages, code, meeting transcripts and an incident report. The graph connects 70 entities through 106 relationships. Each relationship points back to a source, so I can check the claim.”

**Do:** Switch to Notebook 01, **block [3]** (`path = nx.shortest_path`). Follow `Uma → 40-worker limit → Forge` with the cursor. Then point to Uma’s quote below the path.

**Say:** “Here’s the answer to my opening question. The policy tells me Forge has a cap. The meeting tells me Uma recommended it. The test stayed flat through 40 concurrent writers, but at 48, write latency doubled. That’s a reason to investigate storage before adding workers.”

**Say:** “I built part of this graph by hand and reviewed every model suggestion. That extra work matters when comparing the two approaches.”

## 1:20–2:05 · Show vector search on an incident

**Do:** Switch to Notebook 02, **block [4]** (`retrieve = vector_retriever`). Keep the five ranked documents visible.

**Say:** “Now I’ll give both systems the same incident question: Which services directly depend on object storage, and how did the June slowdown affect customers?”

**Do:** Point to the cosine column, then the first three rows.

**Say:** “For vector search, MiniLM turns each document and the question into a list of numbers. FAISS finds the nearest documents. Here, the retry meeting comes first, followed by the postmortem and the service catalog.”

**Do:** Point to `Recall@5: 100%`.

**Say:** “Those are all three sources I’d labeled as relevant. That’s what 100 percent recall means here. It tells me the evidence was available, not whether the model used it correctly.”

## 2:05–2:55 · Trace the same question through GraphRAG

**Do:** Switch to Notebook 03, **block [3]** (`hits = result["hits"]`). Point to `18 candidates → 5 retrieved sources`, then the first two `DEPENDS_ON` lines.

**Say:** “GraphRAG starts with matching entities, like object storage and the June slowdown. LangGraph coordinates the steps, and NetworkX follows relationships up to two hops away. That gives me 18 candidate documents, which I rank down to five.”

**Say:** “This time the service catalog comes first. I can see why: both the download service and Forge depend directly on object storage.”

**Do:** Move to `postmortem/uploads` and point to `June slowdown --DELAYED--> Report delivery`.

**Say:** “The incident report supplies the customer impact. The API still accepted requests, but customers waited longer for new files. Both approaches found all three sources. What I gained from the graph was a path I could inspect.”

## 2:55–3:55 · Compare all ten questions

**Do:** Switch to Notebook 04, **block [5]** (`from src.benchmark import metrics`). Point to the recall column first. Pause before moving to answer points.

**Say:** “I repeated this comparison across ten questions. Both systems used the same documents and could return up to five sources. I passed those sources to the same local Gemma model with the same prompt and temperature.”

**Say:** “Vector search found more of the labeled evidence on average: 88.5 percent recall, compared with 78.8 percent for GraphRAG.”

**Do:** Move the cursor to `17/20` and `15/20`.

**Say:** “But when I graded the answers, the order reversed. I gave each answer up to two points for correctness, completeness and support from the sources. GraphRAG earned 17 out of 20. Vector RAG earned 15.”

**Do:** Scroll to **block [6]** (`def winner`). Point to `Higher recall` and `Higher grade` below the table.

**Say:** “Graph answers scored higher four times, vector answers twice, and four pairs tied. So where did the difference come from?”

## 3:55–4:35 · Explain one win for each method

**Do:** Stay in Notebook 04, **block [6]**. Point to rows **3** and **4**, both labeled `Semantic`.

**Say:** “Question three asked how the team stops retries from overwhelming storage. Vector search found the actual retry policy, so the answer gave the delay limits: one, two and four seconds. Graph search missed that policy.”

**Say:** “Question four went the other way. The graph ranked an unrelated billing discussion first, but still found both sources about on-time reports. Its answer included the 30-day measurement window. For an investigation, I care more about getting all the evidence than having the perfect first result.”

## 4:35–5:00 · Close with a recommendation

**Do:** Return to the README results table. Finish with the report link visible.

**Say:** “I’d start with vector search for policy lookup and use the graph when I need to trace a dependency or decision. My best retrieval result actually combined them: graph filtering followed by vector ranking reached 93.5 percent recall. I haven’t graded hybrid answers, though. With ten questions and one reviewer, that’s the next experiment I’d run.”

**Do:** Pause for two seconds, then stop recording.

---

**If you’re running late:** Skip the win counts at 3:55 and go straight to Q3 and Q4. If the graph is slow to load, switch directly to Notebook 01 and show the source IDs beside Uma’s path.

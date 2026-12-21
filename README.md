# Northstar: GraphRAG vs. vector RAG

**Who recommended limiting the export service to 40 workers, and what did the load test show?** The policy gives the limit. The meeting transcript connects Uma’s recommendation to a doubling of write latency at 48 concurrent writers. This project tests how well two retrieval methods find evidence like this across a fictional engineering organization.

[Read the report (Word)](docs/RAG%20Comparison%20Analysis%20%28Arshi%20S%29.docx) · [Explore the evaluation](notebooks/04_evaluation.ipynb) · [Inspect the grades](results/generation/graded.csv) · [Demo outline](docs/demo_script.md)

## Results

**Vector search retrieved more of the labeled evidence. GraphRAG earned more points from the reviewer.** Both methods answered the same [ten questions](data/benchmark.jsonl) using up to five documents from the same 25-source corpus. Gemma 4 E4B generated all 20 answers locally using the same prompt and temperature (0).

| Method | Precision@5 | Recall@5 | MRR | All labeled sources in top 5 | Answer score |
|---|---:|---:|---:|---:|---:|
| Vector RAG | 52.0% | 88.5% | 0.950 | 7/10 | 15/20 |
| GraphRAG | 44.0% | 78.8% | 0.742 | 6/10 | 17/20 |

- **Q3 · Retry policy:** Vector search found the operational guide and the answer specified the retry delay limits. Graph search found the incident review but missed the guide.
- **Q4 · On-time delivery:** Graph search retrieved both labeled sources, even though a billing discussion ranked first. Its answer included the 30-day measurement window.
- **Q9 · Release decision:** Both ranked the meeting first and found the policy. The API stayed within its error budget, but 13 late exports exceeded the allowance of 12. Both final answers received full credit.

Retrieval metrics are averages over questions. Each answer earned 0–2 points for correctness, completeness and evidence support. The reviewer preferred GraphRAG on four questions and vector RAG on two, with four ties. These are judgments, not accuracy percentages. The sample is small, the graph is partly hand-curated, and one grade was revised after the methods were revealed. The [report](docs/RAG%20Comparison%20Analysis%20%28Arshi%20S%29.docx) also flags a citation issue in Q10.

## Explore the project

All four notebooks include saved outputs. **Start with Notebook 04 to inspect the comparison without downloading models or using an API key.** Each notebook runs independently. The model-generation cells are off by default.

| Notebook | What to look for |
|---|---|
| [01 · Knowledge graph](notebooks/01_knowledge_graph.ipynb) | Follow the path from Uma to Forge and verify a claim against its source. |
| [02 · Vector RAG](notebooks/02_vector_rag.ipynb) | See why changing 40 to 60 can score higher than a correct paraphrase. |
| [03 · GraphRAG](notebooks/03_graph_rag.ipynb) | Inspect LangGraph steps, trace each score, and vary seed count and traversal depth. |
| [04 · Evaluation](notebooks/04_evaluation.ipynb) | Review masked answer pairs, reproduce the metrics and compare all ten questions. |

Download [the interactive graph](results/knowledge_graph.html) and open it locally in a browser. Hover over a relationship to see its type and source ID. The graph has **70 entities and 106 directed relationships**.

## How the pipelines work

```text
                        Same question
                       /             \
             Vector retrieval      Graph retrieval
              MiniLM + FAISS       LangGraph + NetworkX
              nearest vectors      entity links → two-hop search
                       \             /
                  Up to five source documents
                         Same prompt
                     Gemma 4 E4B locally
                      Answer + citations
```

**Vector retrieval.** [LangChain and FAISS](src/retrieval.py) index one normalized 384-dimensional MiniLM embedding per short document. Exact search ranks by squared Euclidean distance, equivalent here to ranking by cosine similarity. No reference answers or relevance labels enter either index.

**Graph retrieval.** LangGraph links query terms to up to six entity names. NetworkX explores up to two hops in either direction while preserving the original claim direction. Each source is ranked by its three strongest distinct edge matches, with less weight for longer paths. Only the selected documents go to the generator, not extra graph facts.

**Graph construction.** The [corpus](data/corpus/) includes seven wiki articles, seven Python examples, seven meeting transcripts, two registers, a decision record and a postmortem. The [builder](src/graph.py) combines parsed registers, [curated triples](data/graph/seed.tsv) and [reviewed suggestions](data/graph/review.csv). Of 26 candidates, 25 were approved and one duplicate was kept only in the log. Compare the [initial](results/experiments/extraction_before.csv) and [revised](results/experiments/extraction_after.csv) extractions to see why reporting a decision is different from proposing it.

**Additional experiment.** Ranking just the graph candidates by cosine similarity reached 93.5% mean recall@5, versus 93.0% for both min-max fusion and reciprocal rank fusion. These are [retrieval-only results](results/experiments/hybrid.csv), not additional graded answers. The [score traces](results/experiments/hybrid.json) show how each document ranked.

## Run locally

Use Python 3.11 from the repository root. The commands below use a macOS/Linux shell. In VS Code or Jupyter, select the `.venv` kernel. For a browser interface, install JupyterLab separately with `python -m pip install jupyterlab`.

```sh
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

| Command | Output |
|---|---|
| `python -m src.graph` | Rebuilds `results/knowledge_graph.html` from local records. |
| `python -m src.benchmark --graph-only` | Writes `results/retrieval/graph_only.*` without replacing the [historical baseline](results/experiments/graph_baseline.json). |
| `python -m src.benchmark` | Recomputes [paired rankings](results/retrieval/comparison.csv) and [retrieval traces](results/retrieval/comparison.json). |
| `python -m src.hybrid` | Recomputes the five local ranking configurations in `results/experiments/`. |

The first vector run downloads `sentence-transformers/all-MiniLM-L6-v2` from Hugging Face. Later runs reuse local embeddings. If you edit `data/corpus/`, run `python scripts/export_corpus.py` and recheck any approvals tied to changed sources before rebuilding.

### Optional: generate new answers with LM Studio

The [original local answers](results/generation/lmstudio.json) are included. To regenerate them, download Gemma 4 E4B in LM Studio. Start the server and load the model from its Developer tab or use the CLI below. Skip the first two commands if already running.

```sh
lms server start --bind 127.0.0.1 --port 1234
lms load google/gemma-4-e4b -c 4096 --parallel 1 --ttl 600
python -m src.benchmark --lmstudio
```

The local client never falls back to a hosted provider. Configure `LM_STUDIO_MODEL` or `LM_STUDIO_API_KEY` in `.env` if needed. The command replaces `results/generation/lmstudio.*`, not `graded.csv`. **Grade new answers in a separate copy** of the generated CSV. Notebook 04 uses the original graded answers to avoid transferring old scores to new text.

### Optional: reproduce extraction with OpenRouter

Copy `.env.example` to `.env` if needed. Set `OPENROUTER_API_KEY` and select a `:free` model with structured output support. The extraction experiment used `nvidia/nemotron-3.5-super-vl:free`; availability and quotas can change. This step sends the selected fictional text and entity names to the provider.

```sh
# Isolated extraction trial; does not change the active graph
python -m src.extract meeting/upload_retries --review results/experiments/trial.csv
```

Only `yes` rows in `data/graph/review.csv` enter the graph. Check the quote, speaker and relationship against the source before approving. Use a fresh trial filename to repeat an extraction on a document already represented in that CSV. `python -m src.benchmark --answers` separately generates hosted answers in `results/generation/openrouter.*`.

Never include `.env`, `.venv/`, `.cache/` or notebook checkpoints in a submission archive.

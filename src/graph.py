"""Build an evidence-linked multigraph from registers and reviewed triples."""
import csv
import hashlib

import networkx as nx
from pyvis.network import Network

from .data import DATA, DOCS, RESULTS

REVIEW = DATA / "graph" / "review.csv"
SEED = DATA / "graph" / "seed.tsv"


def register(source):
    rows = [line for line in DOCS[source].splitlines() if line.startswith("|")]
    for row in rows[2:]:
        yield [field.strip() for field in row.strip("|").split("|")]


def candidate_source_hash(source):
    return hashlib.sha256(DOCS[source].encode()).hexdigest()


def build_graph():
    graph = nx.MultiDiGraph()

    def add(source, left, relation, right, quote=""):
        if source not in DOCS or not left or not right or not relation:
            raise ValueError(f"Invalid triple: {source}, {left}, {relation}, {right}")
        graph.add_edge(left, right, key=(source, relation), source=source,
                       relation=relation, quote=quote)

    for person, team, skill in register("org/directory"):
        graph.add_node(person, kind="Person")
        graph.add_node(skill, kind="Skill")
        graph.add_node(team + " team", kind="Team")
        add("org/directory", person, "MEMBER_OF", team + " team")
        add("org/directory", person, "SPECIALIZES_IN", skill)
    for component, team, dependency in register("org/ownership"):
        graph.add_node(component, kind="Service")
        graph.add_node(dependency, kind="Service")
        graph.add_node("Northstar Export", kind="Project")
        add("org/ownership", component, "OWNED_BY", team + " team")
        add("org/ownership", component, "DEPENDS_ON", dependency)
        add("org/ownership", component, "PART_OF", "Northstar Export")
    with SEED.open(encoding="utf8") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            add(row["source"], row["subject"], row["predicate"], row["object"])
    if REVIEW.exists():
        with REVIEW.open(encoding="utf8", newline="") as f:
            for row in csv.DictReader(f):
                if row["approved"].strip().lower() != "yes":
                    continue
                source = row["source"]
                quote = row["quote"].strip()
                if (not quote or quote not in DOCS[source]
                        or row["digest"] != candidate_source_hash(source)):
                    raise ValueError(f"Recheck stale evidence for {source}")
                add(source, row["subject"], row["predicate"], row["object"], quote)

    for kind, labels in {
        "Proposal": ["Export completion tracking"],
        "Decision": ["40-worker limit", "32-replica ceiling", "Retry strategy",
                     "Filter release", "Archive retention", "Four-attempt limit"],
        "Incident": ["June slowdown", "Completion budget overrun", "Audience mismatch"],
        "Constraint": ["Write bottleneck"],
        "Metric": ["API availability", "Export completion", "Write latency", "Request rate"],
    }.items():
        for label in labels:
            graph.nodes[label]["kind"] = kind
    for label in graph:
        graph.nodes[label].setdefault("kind", "Concept")
    return graph


def visualize(graph):
    net = Network(height="800px", width="100%", directed=True, cdn_resources="in_line")
    for name, attrs in graph.nodes(data=True):
        net.add_node(name, label=name, group=attrs["kind"], title=attrs["kind"])
    for left, right, edge in graph.edges(data=True):
        net.add_edge(left, right, title=edge["relation"] + " | " + edge["source"],
                     label=edge["relation"], font={"size": 9})
    net.show_buttons(filter_=["physics"])
    net.write_html(str(RESULTS / "knowledge_graph.html"), notebook=False)


if __name__ == "__main__":
    g = build_graph()
    visualize(g)
    print(g.number_of_nodes(), "entities,", g.number_of_edges(), "relationships")

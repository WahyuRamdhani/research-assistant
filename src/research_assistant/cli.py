import argparse
from pathlib import Path

from research_assistant.config import load_config
from research_assistant.llm import LocalLLM
from research_assistant.local_store import LocalStore
from research_assistant.query_gate import review_queries
from research_assistant.synthesize import answer_from_local, draft_web_queries, synthesize_final
from research_assistant.web_search import search


def cmd_ingest(args):
    config = load_config()
    llm = LocalLLM(config)
    store = LocalStore(config, llm)
    source_dir = Path(args.source) if args.source else None
    n = store.ingest(source_dir)
    print(f"Ingested {n} chunks into local index at {config.chroma_dir}")


def cmd_ask(args):
    """Pure local RAG. No network call beyond your local Ollama instance."""
    config = load_config()
    llm = LocalLLM(config)
    store = LocalStore(config, llm)
    hits = store.query(args.question, top_k=args.top_k)
    if not hits:
        print("No relevant local documents found. Have you run 'ingest' yet?")
        return
    print(answer_from_local(llm, args.question, hits))


def cmd_research(args):
    """Local RAG + human-gated web search, synthesized into one answer."""
    config = load_config()
    llm = LocalLLM(config)
    store = LocalStore(config, llm)
    hits = store.query(args.question, top_k=args.top_k)

    candidates = draft_web_queries(llm, args.question, hits)
    approved = review_queries(candidates)

    web_results = []
    for q in approved:
        print(f"Searching: {q}")
        web_results.extend(search(config, q, num=args.results_per_query))

    print("\n--- Answer ---\n")
    print(synthesize_final(llm, args.question, hits, web_results))


def main():
    parser = argparse.ArgumentParser(prog="research-assistant")
    sub = parser.add_subparsers(required=True)

    p_ingest = sub.add_parser("ingest", help="Index local files into the vector store")
    p_ingest.add_argument("--source", help="Override SOURCE_DIR for this run")
    p_ingest.set_defaults(func=cmd_ingest)

    p_ask = sub.add_parser("ask", help="Ask a question using only local documents (fully offline)")
    p_ask.add_argument("question")
    p_ask.add_argument("--top-k", type=int, default=5)
    p_ask.set_defaults(func=cmd_ask)

    p_research = sub.add_parser(
        "research", help="Local RAG + human-approved web search, synthesized"
    )
    p_research.add_argument("question")
    p_research.add_argument("--top-k", type=int, default=5)
    p_research.add_argument("--results-per-query", type=int, default=5)
    p_research.set_defaults(func=cmd_research)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()

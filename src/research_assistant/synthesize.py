from research_assistant.llm import LocalLLM

DRAFT_QUERIES_SYSTEM = """You help turn a research question into web search queries.
The user has confidential local documents you can see below for context, but the
search queries you output must be generic topic/keyword queries suitable for a
public search engine. Never quote, paraphrase closely, or include any specific
names, figures, or proprietary details from the local context in the queries.
Output one query per line, 3-5 queries, nothing else."""

LOCAL_QA_SYSTEM = """Answer the user's question using only the provided local
document excerpts. If the excerpts don't contain the answer, say so plainly."""

SYNTHESIZE_SYSTEM = """Combine the local document excerpts and the public web
results into one clear answer to the user's question. Explicitly label which
statements come from the local documents versus the web sources (cite web
sources by their link). Do not repeat verbatim long passages from the local
documents."""


def draft_web_queries(llm: LocalLLM, question: str, local_hits: list[dict]) -> list[str]:
    context = "\n\n".join(h["text"] for h in local_hits)
    raw = llm.chat(DRAFT_QUERIES_SYSTEM, f"Question: {question}\n\nLocal context:\n{context}")
    return [line.strip("- ").strip() for line in raw.splitlines() if line.strip()]


def answer_from_local(llm: LocalLLM, question: str, local_hits: list[dict]) -> str:
    context = "\n\n".join(f"[{h['source']}]\n{h['text']}" for h in local_hits)
    return llm.chat(LOCAL_QA_SYSTEM, f"Question: {question}\n\nExcerpts:\n{context}")


def synthesize_final(
    llm: LocalLLM, question: str, local_hits: list[dict], web_results: list[dict]
) -> str:
    local_context = "\n\n".join(f"[{h['source']}]\n{h['text']}" for h in local_hits)
    web_context = "\n\n".join(
        f"{r['title']} ({r['link']})\n{r['snippet']}" for r in web_results
    )
    prompt = (
        f"Question: {question}\n\n"
        f"Local document excerpts:\n{local_context}\n\n"
        f"Web results:\n{web_context}"
    )
    return llm.chat(SYNTHESIZE_SYSTEM, prompt)

"""Avaliação determinística de rankings com relevância previamente anotada."""
from statistics import mean
from dataclasses import dataclass

@dataclass(frozen=True)
class Case:
    query_id: str
    relevant: tuple[str,...]
    baseline: tuple[str,...]
    candidate: tuple[str,...]
    citations: tuple[str,...] = ()

def _unique(ids, label):
    # Valide os tipos antes de montar um conjunto: listas e dicionários não são hashable.
    if not isinstance(ids, (list, tuple)) or any(
        not isinstance(item, str) or not item.strip() for item in ids
    ):
        raise ValueError(f"{label}: IDs must be non-empty strings")
    if len(ids) != len(set(ids)):
        raise ValueError(f"{label}: IDs must be non-empty and unique")
    return set(ids)

def metrics(relevant, ranked, k):
    """A precisão@k usa k como denominador, mesmo se o ranking for curto."""
    if isinstance(k,bool) or not isinstance(k,int) or not 1<=k<=100:
        raise ValueError("k must be an integer from 1 to 100")
    truth=_unique(relevant,"Relevant")
    _unique(ranked,"Ranked")
    if not truth:
        raise ValueError("Each query must declare at least one relevant item")
    top=ranked[:k]
    hits=sum(item in truth for item in top)
    first=next((rank for rank,item in enumerate(top,1) if item in truth),None)
    return {"precision":hits/k,"recall":hits/len(truth),"mrr":1/first if first else 0.0}

def evaluate(cases, k):
    if not cases or len(cases)>250:
        raise ValueError("Provide between 1 and 250 query cases")
    _unique([c.query_id for c in cases],"Query")
    rows=[]
    for case in cases:
        relevant = _unique(case.relevant, "Relevant")
        cited = _unique(case.citations, "Citations")
        baseline=metrics(case.relevant,case.baseline,k)
        candidate=metrics(case.relevant,case.candidate,k)
        citation_accuracy=(len(cited&relevant)/len(cited)) if cited else None
        citation_retrieved=(len(cited&set(case.candidate[:k]))/len(cited)) if cited else None
        rows.append({
            "query_id":case.query_id,"baseline":baseline,"candidate":candidate,
            "citation_precision":citation_accuracy,"citation_in_top_k":citation_retrieved
        })
    keys=("precision","recall","mrr")
    aggregates={which:{metric:mean(row[which][metric] for row in rows) for metric in keys} for which in ("baseline","candidate")}
    delta={metric:aggregates["candidate"][metric]-aggregates["baseline"][metric] for metric in keys}
    present=[r for r in rows if r["citation_precision"] is not None]
    return {"k":k,"query_count":len(rows),"baseline":aggregates["baseline"],"candidate":aggregates["candidate"],"delta":delta,
            "citation_metrics":{"evaluated_queries":len(present),
                                "precision":mean(r["citation_precision"] for r in present) if present else None,
                                "in_top_k":mean(r["citation_in_top_k"] for r in present) if present else None},
            "queries":rows}

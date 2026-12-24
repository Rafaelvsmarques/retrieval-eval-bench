# Retrieval Eval Bench

[Executar](#executar-localmente) · [API](app.py) · [Testes](#testes) · [English](#english)

### A nova busca melhorou o primeiro resultado?

Imagine que o único documento relevante subiu da terceira posição para a primeira. A precisão nos três primeiros continua em 1/3, mas o reciprocal rank (RR) passa de 1/3 para 1. Compare as métricas lado a lado para enxergar essa diferença.

Avaliação determinística de rankings de recuperação usados em sistemas RAG.

Compare baseline and candidate rankings using labelled document IDs, precision@k, recall@k, MRR@k and reference checks.

## Português

**Problema:** aplicações empresariais precisam de processos reproduzíveis e verificáveis; este laboratório é parte do portfólio de aprendizagem de Rafael Marques, sem dados reais ou alegação de implantação comercial.

**Arquitetura:** FastAPI/Pydantic → casos rotulados → métricas por consulta → médias macro e diferenças. Precision@k tem denominador fixo k; recall usa o total relevante; MRR usa o primeiro resultado relevante no top-k. A precisão de citações mede a proporção de IDs citados que são relevantes; a presença no top-k é calculada separadamente. As médias de citações incluem apenas consultas com citações. Essas métricas não avaliam a veracidade do texto. Nenhum LLM é chamado.

### Fluxo de avaliação / Evaluation flow

```mermaid
flowchart LR
  A[Casos sintéticos rotulados] --> B[Rankings de referência e candidato]
  B --> C[Validação FastAPI / Pydantic]
  C --> D[Precision, recall, MRR e citações]
  D --> E[Comparação das médias]
```

### Executar localmente

Requer Python 3.12. Use um ambiente virtual e as dependências declaradas.

```sh
python -m venv .venv
# Linux/macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Abra http://127.0.0.1:8000 para a interface e /docs para Swagger/OpenAPI. Não faça deploy público sem adicionar autenticação, limites de requisição, segurança operacional e validação específica. Todos os casos são sintéticos.

### Testes

```sh
python -m unittest discover -s tests -v
# Opcional: Node.js 22+ para regressões da interface
node --test tests/ui.test.mjs
```

Os testes Python cobrem o cálculo de métricas, a validação de identificadores e o contrato HTTP. O teste Node.js verifica que uma resposta antiga não sobrescreve uma avaliação mais recente. Consulte o [histórico da CI](https://github.com/Rafaelvsmarques/retrieval-eval-bench/actions/workflows/test.yml) para resultados por commit.

## English

Evaluate retrieval rankings against synthetic relevance judgements, with explicitly defined top-k metrics. Citation checks are ID-based: citation precision measures relevance and citation-in-top-k measures retrieval coverage independently. Citation aggregates include only queries with citations. These metrics do not assess factual correctness, grounded generation, latency or a production RAG system.

Run the commands above; API endpoints: POST /api/evaluate: k and cases (query_id, relevant, baseline, candidate, optional citations).

Reference: [Retrieval Eval Bench technical context](https://learn.microsoft.com/azure/architecture/ai-ml/guide/rag/rag-information-retrieval).

## Transparência / Attribution

Código e documentação produzidos com assistência de IA e validação automatizada. Protótipo educacional original, não produto de produção ou evidência de autoria independente; uso somente com dados sintéticos. [Security notes](SECURITY.md).

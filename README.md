# Retrieval Eval Bench

[API](app.py) · [Casos de teste](tests/) · [English](#english)

### A nova busca melhorou o primeiro resultado?

Imagine que o único documento relevante subiu da terceira posição para a primeira. A precisão nos três primeiros continua em 1/3, mas o ranking recíproco passa de 1/3 para 1. Compare as métricas lado a lado para enxergar essa diferença.

Avaliação determinística de rankings de recuperação usados em sistemas RAG.

Compare baseline and candidate rankings using labelled document IDs, precision@k, recall@k, MRR@k and reference checks.

## Português

**Problema:** aplicações empresariais precisam de processos reproduzíveis e verificáveis; este laboratório é parte do portfólio de aprendizagem de Rafael Marques, sem dados reais ou alegação de implantação comercial.

**Arquitetura:** FastAPI/Pydantic → casos rotulados → métricas por consulta → médias macro e diferenças. Precision@k tem denominador fixo k; recall usa o total relevante; MRR usa o primeiro resultado relevante no top-k. Precisão de citações verifica IDs rotulados e presença no top-k; não avalia verdade do texto. Nenhum LLM é chamado.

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

Verificação local: 10 testes Python aprovados, incluindo contrato HTTP via TestClient. Dependências instaladas no ambiente de validação: FastAPI 0.141.1, Pydantic 2.13.4, httpx 0.28.1. O cliente de teste apresentou aviso de depreciação; não houve falhas. CI configurada para repetir os testes, não pressupõe aprovação até aparecer uma execução real.

## English

Evaluate retrieval rankings against synthetic relevance judgements, with explicitly defined top-k metrics. Citation checks are ID-based; they do not assess factual correctness, grounded generation, latency or a production RAG system.

Run the commands above; API endpoints: POST /api/evaluate: k and cases (query_id, relevant, baseline, candidate, optional citations).

Reference: [Retrieval Eval Bench technical context](https://learn.microsoft.com/azure/architecture/ai-ml/guide/rag/rag-information-retrieval).

## Transparência / Attribution

Código e documentação produzidos com assistência de IA e validação automatizada. Protótipo educacional original, não produto de produção ou evidência de autoria independente; uso somente com dados sintéticos. [Security notes](SECURITY.md).


## Revisão incremental V5 — 19/12/2026

Tipos de identificadores inválidos são rejeitados explicitamente antes da operação de conjunto, inclusive listas e dicionários. Regressões incluídas: 12 testes locais aprovados. A revisão é técnica e parcial; não representa certificação, auditoria de segurança integral ou autoria exclusivamente humana.

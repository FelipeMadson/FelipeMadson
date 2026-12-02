<p align="right">
  <strong>pt-BR</strong> · <a href="./README.en.md">EN</a>
</p>

<p align="center">
  <a href="https://github.com/FelipeMadson">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
      <img alt="Felipe Madison — Sistemas de IA Aplicada, RAG &amp; Engenharia Full-Stack" src="./assets/hero-dark.svg" width="100%" />
    </picture>
  </a>
</p>

Desenvolvo sistemas de busca com citação verificável e automação de operações — usando IA com critério, validação determinística no código e revisão humana onde a decisão exige responsabilidade.

### Áreas & stack

- **Python & FastAPI**: APIs REST com modelagem relacional, regras de SLA, autenticação e testes automatizados.
- **TypeScript, React & Next.js**: interfaces responsivas, acessíveis por teclado e com estados reais bem cuidados.
- **PostgreSQL & pgvector**: busca híbrida (`tsvector` + vetor com RRF), migrações versionadas e isolamento de consultas.
- **IA Aplicada & Qualidade**: RAG com citação validada em código, avaliação reproduzível, Docker e CI no GitHub Actions.

### O que eu construo

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/FelipeMadson/doc-citavel-rag">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="./assets/card-doc-citavel-dark.svg" />
          <source media="(prefers-color-scheme: light)" srcset="./assets/card-doc-citavel-light.svg" />
          <img alt="Doc Citável" src="./assets/card-doc-citavel-dark.svg" width="100%" />
        </picture>
      </a>
      <br />
      <strong><a href="https://github.com/FelipeMadson/doc-citavel-rag">Doc Citável</a></strong>
      <br />
      <sub>Pergunte a um regulamento e receba a resposta citada por artigo, com a citação conferida no código.</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/FelipeMadson/chamados-sla">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="./assets/card-chamados-sla-dark.svg" />
          <source media="(prefers-color-scheme: light)" srcset="./assets/card-chamados-sla-light.svg" />
          <img alt="Chamados SLA" src="./assets/card-chamados-sla-dark.svg" width="100%" />
        </picture>
      </a>
      <br />
      <strong><a href="https://github.com/FelipeMadson/chamados-sla">Chamados SLA</a></strong> · <a href="https://felipemadson.github.io/chamados-sla/">Demo</a>
      <br />
      <sub>Organize filas de suporte por risco real de atraso e sugira respostas da documentação da equipe, sempre com revisão humana.</sub>
    </td>
  </tr>
</table>

### Evidências verificáveis

| Projeto | Resultado medido | Fonte |
|---|---|---|
| **Doc Citável** | `94,4%` recall@5 (`34/36`), `72,2%` de artigo exato e `100%` de recusa (`8/8`) no conjunto de teste; filtro por PDF zerou citações cruzadas no controle IFCE (`2/10 → 0/10`) | [eval/resultados.md](https://github.com/FelipeMadson/doc-citavel-rag/blob/main/eval/resultados.md) |
| **Chamados SLA** | `52` testes na API (`95,99%` de cobertura em PostgreSQL), `43` testes de interface, E2E com Playwright e checagens de segurança (`ruff`, `mypy`, `bandit`, `pip-audit`) no CI | [Actions](https://github.com/FelipeMadson/chamados-sla/actions) · [Demo](https://felipemadson.github.io/chamados-sla/) |

<p align="left">
  <a href="https://www.linkedin.com/in/felipe-madison/">LinkedIn</a> · <a href="mailto:felipemadson190@gmail.com">felipemadson190@gmail.com</a>
</p>

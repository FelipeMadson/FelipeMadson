<p align="right">
  <a href="./README.md">pt-BR</a> · <strong>EN</strong>
</p>

<p align="center">
  <a href="https://github.com/FelipeMadson">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-en-dark.svg" />
      <source media="(prefers-color-scheme: light)" srcset="./assets/hero-en-light.svg" />
      <img alt="Felipe Madison — Applied AI Systems, RAG &amp; Full-Stack Engineering" src="./assets/hero-en-dark.svg" width="100%" />
    </picture>
  </a>
</p>

I build verifiable citation retrieval systems and service operations tools — applying AI with discipline, deterministic code verification, and human review where decisions carry real accountability.

### Focus & stack

- **Python & FastAPI**: REST APIs with relational modeling, SLA rules, authentication, and automated test suites.
- **TypeScript, React & Next.js**: responsive, keyboard-accessible interfaces with carefully handled real states.
- **PostgreSQL & pgvector**: hybrid search (`tsvector` + vector RRF), versioned migrations, and query isolation.
- **Applied AI & Quality**: code-verified RAG citations, reproducible evaluations, Docker, and GitHub Actions CI.

### What I build

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="https://github.com/FelipeMadson/doc-citavel-rag">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="./assets/card-doc-citavel-en-dark.svg" />
          <source media="(prefers-color-scheme: light)" srcset="./assets/card-doc-citavel-en-light.svg" />
          <img alt="Doc Citável" src="./assets/card-doc-citavel-en-dark.svg" width="100%" />
        </picture>
      </a>
      <br />
      <strong><a href="https://github.com/FelipeMadson/doc-citavel-rag">Doc Citável</a></strong>
      <br />
      <sub>Ask a regulation and get an article-cited answer, with every citation verified in code.</sub>
    </td>
    <td width="50%" valign="top">
      <a href="https://github.com/FelipeMadson/chamados-sla">
        <picture>
          <source media="(prefers-color-scheme: dark)" srcset="./assets/card-chamados-sla-en-dark.svg" />
          <source media="(prefers-color-scheme: light)" srcset="./assets/card-chamados-sla-en-light.svg" />
          <img alt="Chamados SLA" src="./assets/card-chamados-sla-en-dark.svg" width="100%" />
        </picture>
      </a>
      <br />
      <strong><a href="https://github.com/FelipeMadson/chamados-sla">Chamados SLA</a></strong> · <a href="https://felipemadson.github.io/chamados-sla/">Live Demo</a>
      <br />
      <sub>Prioritize support queues by real breach risk and draft answers from team docs, always with human review.</sub>
    </td>
  </tr>
</table>

### Verifiable evidence

| Project | Measured outcome | Source |
|---|---|---|
| **Doc Citável** | `94.4%` recall@5 (`34/36`), `72.2%` exact-article citation, and `100%` abstention (`8/8`) on the test set; per-PDF filtering eliminated cross-document leaks on the IFCE control corpus (`2/10 → 0/10`) | [eval/resultados.md](https://github.com/FelipeMadson/doc-citavel-rag/blob/main/eval/resultados.md) |
| **Chamados SLA** | `52` API tests (`95.99%` coverage on PostgreSQL), `43` UI tests, Playwright E2E flow, and security checks (`ruff`, `mypy`, `bandit`, `pip-audit`) in CI | [Actions](https://github.com/FelipeMadson/chamados-sla/actions) · [Live Demo](https://felipemadson.github.io/chamados-sla/) |

<p align="left">
  <a href="https://www.linkedin.com/in/felipe-madison/">LinkedIn</a> · <a href="mailto:felipemadson190@gmail.com">felipemadson190@gmail.com</a>
</p>

<div align="center">

<!-- HERO BANNER (dark / light adaptive, self-hosted) -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/hero-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/hero-light.svg" />
  <img src="./assets/hero-dark.svg" width="100%" alt="Sumit Raj — Data Analytics, Applied AI & RAG, Full-Stack Engineering" />
</picture>

<br/>

<!-- ACTION BAR -->
<p align="center">
  <a href="https://www.linkedin.com/in/sumit-raj-29402828b"><img src="https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn" /></a>
  <a href="mailto:sumitrajslm2018@gmail.com"><img src="https://img.shields.io/badge/Email-Say_Hello-0F172A?style=for-the-badge&logo=gmail&logoColor=22D3EE" alt="Email" /></a>
  <a href="https://clinical-risk-ai.vercel.app"><img src="https://img.shields.io/badge/Flagship_App-Live_Demo-0D9488?style=for-the-badge&logo=vercel&logoColor=white" alt="Live Flagship App" /></a>
  <a href="https://github.com/Sumit95233?tab=followers"><img src="https://img.shields.io/badge/GitHub-%40Sumit95233-1E293B?style=for-the-badge&logo=github&logoColor=white" alt="GitHub" /></a>
</p>

<p align="center">
  <sub>
    <a href="#-about">About</a> &nbsp;·&nbsp;
    <a href="#-featured-builds">Featured Builds</a> &nbsp;·&nbsp;
    <a href="#-tech-stack">Tech Stack</a> &nbsp;·&nbsp;
    <a href="#-rag-architecture">RAG Architecture</a> &nbsp;·&nbsp;
    <a href="#-github-telemetry">Telemetry</a>
  </sub>
</p>

</div>

---

## 👋 About

I'm a **B.E. Computer Science & Engineering** student at **Chandigarh University (Class of 2027)** focused on turning messy data into measurable decisions — spanning SQL & Power BI analytics, calibrated ML, citation-grounded RAG, and deployed full-stack web apps.

<table>
  <tr>
    <td width="33.3%" valign="top">
      <h4 align="center">📊 Data &amp; Analytics</h4>
      <p align="center"><sub>Cleaning messy datasets, writing analytical SQL (CTEs, window functions), EDA &amp; storytelling in Power BI.</sub></p>
    </td>
    <td width="33.3%" valign="top">
      <h4 align="center">🧠 Applied AI &amp; RAG</h4>
      <p align="center"><sub>XGBoost / LightGBM with SHAP, hybrid BM25 + dense retrieval, citation validation, abstention &amp; GraphRAG agents.</sub></p>
    </td>
    <td width="33.3%" valign="top">
      <h4 align="center">🌐 Full-Stack Systems</h4>
      <p align="center"><sub>End-to-end apps with React 19, Vite, Tailwind v4, FastAPI, Express, PostgreSQL, MongoDB &amp; Neo4j.</sub></p>
    </td>
  </tr>
</table>

<p align="center">
  <code>🎓 B.E. CSE '27</code> &nbsp;·&nbsp;
  <code>🧩 400+ DSA Solved</code> &nbsp;·&nbsp;
  <code>🚀 2 Live Web Apps</code> &nbsp;·&nbsp;
  <code>🎯 Open to Data Analyst / Applied AI Roles</code>
</p>

---

## 🚀 Featured Builds

<table>
  <tr>
    <td width="50%" valign="top">
      <h3>🩺 Clinical Risk AI &nbsp;<sub><code>LIVE</code></sub></h3>
      <p>Voice-first, explainable multi-disease risk prediction, multimodal lab report triage &amp; family health vault supporting <b>45+ languages</b>.</p>
      <ul>
        <li>Calibrated <b>XGBoost / LightGBM</b> models with live <b>SHAP</b> explanations</li>
        <li><b>Gemini multimodal</b> audio STT, report parsing &amp; voice-out care replies</li>
        <li>Always-on <b>FastAPI + PostgreSQL 18</b> (Railway) &amp; <b>React 19</b> (Vercel)</li>
      </ul>
      <p><code>React 19</code> <code>FastAPI</code> <code>PostgreSQL</code> <code>XGBoost</code> <code>SHAP</code></p>
      <p>
        <a href="https://clinical-risk-ai.vercel.app"><b>Live App ↗</b></a> &nbsp;·&nbsp;
        <a href="https://clinical-risk-ai-api-production.up.railway.app/docs">API Docs</a> &nbsp;·&nbsp;
        <a href="https://github.com/Sumit95233/clinical-risk-ai">Source</a>
      </p>
    </td>
    <td width="50%" valign="top">
      <h3>📄 Docsy &nbsp;<sub><code>RAG</code></sub></h3>
      <p>Citation-grounded RAG for insurance policies, rental agreements &amp; loan docs that flags risk and says <i>"I don't know"</i> when evidence is weak.</p>
      <ul>
        <li>Clause-aware hierarchical chunking + <b>Hybrid BM25 &amp; bge-small (RRF)</b></li>
        <li><b>1-doc eval (n=46):</b> <code>hit@5 = 1.00</code> · <code>MRR = 0.93</code> · <code>8/8</code> refusal</li>
        <li><b>37/38</b> valid citations, 10-pattern risk score (0–100) &amp; EN/HI/Hinglish</li>
      </ul>
      <p><code>Python</code> <code>PyMuPDF</code> <code>BM25</code> <code>Gemini</code> <code>Streamlit</code></p>
      <p>
        <a href="https://github.com/Sumit95233/docsy"><b>Source &amp; Eval ↗</b></a>
      </p>
    </td>
  </tr>
  <tr>
    <td width="50%" valign="top">
      <h3>🔍 ClueGrid &nbsp;<sub><code>GRAPHRAG</code></sub></h3>
      <p>Multi-modal fraud &amp; contradiction investigation workspace cross-checking <b>6+ evidence types</b> (audio, PDF, WhatsApp, bank statements).</p>
      <ul>
        <li>Connects entities &amp; timelines inside a <b>Neo4j Knowledge Graph</b></li>
        <li>Hybrid vector search (<b>Qdrant</b>) paired with <b>DuckDB SQL</b> math checks</li>
        <li>Orchestrated via a <b>LangGraph</b> agent with FastAPI + TypeScript UI</li>
      </ul>
      <p><code>LangGraph</code> <code>Neo4j</code> <code>Qdrant</code> <code>DuckDB</code> <code>TypeScript</code></p>
      <p>
        <a href="https://github.com/Sumit95233/cluegrid"><b>Source ↗</b></a>
      </p>
    </td>
    <td width="50%" valign="top">
      <h3>🤝 Serve-X &nbsp;<sub><code>LIVE</code></sub></h3>
      <p>Full-stack platform connecting donors with verified Indian NGOs for transparent fundraising, item matching &amp; <b>Section 80G</b> receipts.</p>
      <ul>
        <li><b>Razorpay</b> payments with <b>HMAC-SHA256</b> verification &amp; idempotent webhooks</li>
        <li><b>Leaflet</b> NGO locator map, Google OAuth role guards &amp; audit logs</li>
        <li>Backed by <b>41 passing</b> Vitest + Supertest API integration tests</li>
      </ul>
      <p><code>React 19</code> <code>Express</code> <code>MongoDB</code> <code>Razorpay</code> <code>Vitest</code></p>
      <p>
        <a href="https://serve-x-sigma.vercel.app"><b>Live App ↗</b></a> &nbsp;·&nbsp;
        <a href="https://github.com/Sumit95233/SERVE-X">Source</a>
      </p>
    </td>
  </tr>
</table>

<details>
  <summary><b>More Data, ML &amp; Web Projects</b></summary>
  <br/>

  | Project | Focus | Highlight | Links |
  | :--- | :--- | :--- | :--- |
  | **forest-cover-classification** | ML · Theory | 581k plots · **XGBoost F1 = 0.8458** (vs Logistic `0.7603`), hand derivations &amp; threshold analysis | [Source](https://github.com/Sumit95233/forest-cover-classification) |
  | **Student Performance Analysis** | NumPy · Stats | 1,000-student EDA implemented purely on NumPy arrays &amp; stats (no Pandas) | [Source](https://github.com/Sumit95233/Student-performance-analysis-numpy) |
  | **Python Sales Data Analysis** | Analytics | Revenue, order, category, customer &amp; date-range insights with CSV export | [Source](https://github.com/Sumit95233/Python-Sales-Data-Analysis) |
  | **E-Cart with Live Support** | Web App | Responsive e-commerce storefront featuring integrated live support | [Source](https://github.com/Sumit95233/E-Cart-with-live-support) |

</details>

---

## ⚡ Tech Stack

<table>
  <tr>
    <td width="22%"><b>Languages</b></td>
    <td>
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i=python,js,ts,mysql&theme=dark" />
        <source media="(prefers-color-scheme: light)" srcset="https://skillicons.dev/icons?i=python,js,ts,mysql&theme=light" />
        <img src="https://skillicons.dev/icons?i=python,js,ts,mysql&theme=dark" height="34" alt="Python, JavaScript, TypeScript, SQL" />
      </picture>
    </td>
  </tr>
  <tr>
    <td><b>Analytics &amp; BI</b></td>
    <td>
      <code>Pandas</code> <code>NumPy</code> <code>Matplotlib</code> <code>Seaborn</code> <code>Power BI</code> <code>DAX</code> <code>Power Query</code> <code>Excel</code> <code>Jupyter</code> <code>DuckDB</code>
    </td>
  </tr>
  <tr>
    <td><b>AI / ML &amp; RAG</b></td>
    <td>
      <code>XGBoost</code> <code>LightGBM</code> <code>scikit-learn</code> <code>SHAP</code> <code>LangGraph</code> <code>LangChain</code> <code>Gemini API</code> <code>Hugging Face</code> <code>BM25</code> <code>Qdrant</code> <code>ChromaDB</code> <code>FAISS</code>
    </td>
  </tr>
  <tr>
    <td><b>Frontend</b></td>
    <td>
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i=react,vite,tailwind,html,css&theme=dark" />
        <source media="(prefers-color-scheme: light)" srcset="https://skillicons.dev/icons?i=react,vite,tailwind,html,css&theme=light" />
        <img src="https://skillicons.dev/icons?i=react,vite,tailwind,html,css&theme=dark" height="34" alt="React, Vite, Tailwind CSS, HTML, CSS" />
      </picture>
      &nbsp;<code>Streamlit</code>
    </td>
  </tr>
  <tr>
    <td><b>Backend &amp; Data</b></td>
    <td>
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i=fastapi,nodejs,express,postgres,mongodb&theme=dark" />
        <source media="(prefers-color-scheme: light)" srcset="https://skillicons.dev/icons?i=fastapi,nodejs,express,postgres,mongodb&theme=light" />
        <img src="https://skillicons.dev/icons?i=fastapi,nodejs,express,postgres,mongodb&theme=dark" height="34" alt="FastAPI, Node.js, Express, PostgreSQL, MongoDB" />
      </picture>
      &nbsp;<code>Neo4j</code>
    </td>
  </tr>
  <tr>
    <td><b>Infra &amp; Testing</b></td>
    <td>
      <picture>
        <source media="(prefers-color-scheme: dark)" srcset="https://skillicons.dev/icons?i=git,github,githubactions,docker,vercel,vscode&theme=dark" />
        <source media="(prefers-color-scheme: light)" srcset="https://skillicons.dev/icons?i=git,github,githubactions,docker,vercel,vscode&theme=light" />
        <img src="https://skillicons.dev/icons?i=git,github,githubactions,docker,vercel,vscode&theme=dark" height="34" alt="Git, GitHub, GitHub Actions, Docker, Vercel, VS Code" />
      </picture>
      &nbsp;<code>Railway</code> <code>pytest</code> <code>Vitest</code>
    </td>
  </tr>
</table>

---

## 🧠 RAG Architecture

How I design citation-grounded retrieval systems (implemented in **[Docsy](https://github.com/Sumit95233/docsy)**):

```mermaid
flowchart LR
    classDef base fill:#0F172A,stroke:#334155,color:#F8FAFC,stroke-width:1px
    classDef hi fill:#0B2533,stroke:#22D3EE,color:#E0F2FE,stroke-width:1.4px
    classDef ok fill:#0A251E,stroke:#34D399,color:#D1FAE5,stroke-width:1.4px

    PDF["PDF Document"] --> SPLIT["Clause-Aware Splitter\n(hierarchical IDs)"]
    SPLIT --> BM25["BM25 Index\n(exact terms)"]
    SPLIT --> VEC["Dense Vectors\n(bge-small)"]
    Q["User Question"] --> BM25
    Q --> VEC
    BM25 --> RRF["RRF Hybrid Fusion"]
    VEC --> RRF
    RRF --> LLM["Grounded LLM\n(or NOT_FOUND)"]
    LLM --> VERIFY["Citation Verifier\n(drop invented IDs)"]
    VERIFY --> OUT["Verified Answer\n+ Source Clause"]

    class PDF,BM25,VEC,Q base
    class SPLIT,RRF,LLM,VERIFY hi
    class OUT ok
```

---

## 🏆 Certifications

<p align="center">
  <img src="https://img.shields.io/badge/Google-Data_Analytics_Professional-0284C7?style=for-the-badge&logo=google&logoColor=white" alt="Google Data Analytics Professional" />
  <img src="https://img.shields.io/badge/Certified-SQL_for_Data_Analysis-4F46E5?style=for-the-badge&logo=postgresql&logoColor=white" alt="SQL for Data Analysis" />
  <img src="https://img.shields.io/badge/Certified-Power_BI_Fundamentals-059669?style=for-the-badge&logo=powerbi&logoColor=white" alt="Power BI Fundamentals" />
</p>

---

## 📈 GitHub Telemetry

<div align="center">

<!-- AUTO-GENERATED DAILY VIA GITHUB ACTIONS (zero external rate limits) -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/stats-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/stats-light.svg" />
  <img src="./assets/stats-dark.svg" width="100%" alt="GitHub Telemetry — Contributions, Repos, Languages, and Activity" />
</picture>

<br/>

<!-- 3D CONTRIBUTION SKYLINE (auto-generated daily by profile-3d.yml) -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./profile-3d-contrib/profile-night-view.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./profile-3d-contrib/profile-green-animate.svg" />
  <img src="./profile-3d-contrib/profile-night-view.svg" width="100%" alt="3D Contribution Skyline" />
</picture>

<br/>

<!-- FOOTER BANNER -->
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="./assets/footer-dark.svg" />
  <source media="(prefers-color-scheme: light)" srcset="./assets/footer-light.svg" />
  <img src="./assets/footer-dark.svg" width="100%" alt="Thanks for stopping by — Sumit Raj" />
</picture>

</div>

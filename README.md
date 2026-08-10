<div align="center">

# 🛡️ Anonímetro

**Mede o risco de reidentificação de bases de dados e emite parecer técnico-jurídico sob a LGPD**

*Anonimizado ou pseudonimizado? Pare de responder no achismo — meça.*

![Python](https://img.shields.io/badge/Python-3.11+-3776AB?logo=python&logoColor=white)
![Status](https://img.shields.io/badge/status-em%20desenvolvimento-orange)
![Licença](https://img.shields.io/badge/licen%C3%A7a-MIT-green)
![LGPD](https://img.shields.io/badge/LGPD-arts.%205%C2%BA%20e%2012-blue)

[💼 LinkedIn](https://www.linkedin.com/in/arthur-martins-677a193a4) · 📧 arthur.apxgp@gmail.com · 📍 Uberlândia, MG

</div>

---

## 💡 Por que este projeto existe

A LGPD trata de forma radicalmente diferente o dado **anonimizado** (fora do escopo da lei, art. 12) e o **pseudonimizado** (ainda é dado pessoal, com todas as obrigações). Na prática, porém, a maioria das empresas classifica suas bases no achismo: remove o nome, o CPF, e declara a base "anônima" — ignorando que combinações de atributos comuns (CEP + data de nascimento + sexo, por exemplo) permitem reidentificar indivíduos.

O **Anonímetro** ataca essa lacuna: recebe uma base de dados, mede objetivamente o risco de reidentificação com métricas consagradas na literatura e devolve um **parecer automatizado** que classifica a base e fundamenta a conclusão no dispositivo legal e no critério técnico — a ponte entre o time de dados e o jurídico.

## ⚙️ O que ele faz

**Análise de risco.** Detecção assistida de quasi-identificadores, cálculo de **k-anonimato** por classe de equivalência, **l-diversidade** e **t-closeness** para atributos sensíveis, e score de risco de reidentificação nos modelos *prosecutor*, *journalist* e *marketer*.

**Parecer técnico-jurídico.** Relatório em Markdown/PDF que classifica a base (anonimizada × pseudonimizada × identificada), cita o fundamento legal (LGPD, arts. 5º e 12, e o Guia de Anonimização da ANPD) e recomenda medidas de mitigação (generalização, supressão, agregação).

**Privacy by design de fábrica.** O projeto só usa bases públicas (Adult/UCI) e dados sintéticos gerados com Faker — nenhum dado pessoal real entra no repositório, e isso é decisão de arquitetura, não acaso.

## 🚀 Uso previsto (CLI do MVP)

```bash
# análise de uma base CSV
anonimetro analisar dados.csv --quasi-id cep,nascimento,sexo --sensivel diagnostico

# saída: k mínimo, distribuição das classes de equivalência,
# risco de reidentificação e parecer em ./relatorios/parecer.md
```

## 🗺️ Roadmap

- [x] **Fase 0** — Repositório, escopo do MVP e board Kanban (ago/2026)
- [ ] **Fase 1** — Fundamentação: fichamentos de k-anonimato, ARX, Guia ANPD em `/docs` (ago/2026)
- [ ] **Fase 2** — MVP em Python/pandas com testes pytest (set–out/2026)
- [ ] **Fase 3** — API FastAPI + Docker + CI com GitHub Actions (out–nov/2026)
- [ ] **Fase 4** — Release v1.0, demo e documentação completa (nov/2026)
- [ ] **Fase 5** — Artigo científico (alvo: WTICG/SBSeg 2027 + preprint no Zenodo)

## 🧰 Stack

`Python` · `pandas` · `pytest` · `FastAPI` (fase 3) · `Docker` (fase 3) · `GitHub Actions` (fase 3)

## 📚 Fundamentação

- SWEENEY, L. *k-anonymity: a model for protecting privacy* (2002)
- MACHANAVAJJHALA, A. et al. *l-diversity: privacy beyond k-anonymity* (2007)
- LI, N. et al. *t-closeness: privacy beyond k-anonymity and l-diversity* (2007)
- ANPD — *Guia Orientativo de Anonimização e Pseudonimização*
- Lei nº 13.709/2018 (LGPD), arts. 5º, 12 e 13

## ⚖️ Aviso

O parecer gerado é um **instrumento técnico de apoio à decisão** e não substitui análise jurídica formal do caso concreto. Nenhum dado pessoal real é processado neste repositório.

---

<div align="center">

Feito por **Arthur Moreira Martins** — Bacharel em Direito, graduando em ADS.<br>
Segurança da Informação · Compliance de TI · LGPD

</div>

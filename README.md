# Mecânica Quântica Animada

Notas de aula de **Mecânica Quântica I** (IF-UFRJ, Profa. Malena Hor-Meyll, baseadas em Cohen-Tannoudji, Diu e Laloë) em formato de livro Quarto/HTML, com as 10 listas de exercícios encaixadas no texto e perguntas interativas.

## Estrutura
- `cap1.qmd` … `cap5.qmd`: um capítulo da apostila cada; incluem os arquivos de `secoes/` (texto copiado da apostila, na ordem, com os exercícios e as perguntas).
- `index.qmd`: capa e informações da disciplina.
- `_extensions/`: `shortiquiz` (fork `Wizorx/shortiquiz`, ramo `latex-answers`: respostas em LaTeX com KaTeX) e `stepbystep`.
- `theme.scss`, `_header.html`, `_katex-fast.html`, `_overflow.html`: tema, KaTeX (renderização rápida) e contenção de equações largas na coluna central.
- `tools/`: `check_chunk.py` (confere um arquivo de seção: lint + render + KaTeX), `audit.py` (exercícios, gates, tags), `crop_fig.py`.

## Como gerar
```
quarto render
```
O site sai em `_book/`. Publicação: `quarto publish gh-pages`.

## Convenções
- Equações com os mesmos números da apostila (`\tag{N.M}`); fórmulas em KaTeX; macros em `_macros.qmd`.
- Nas integrais o diferencial vem no **fim** do integrando (`\int f\,\dd x`).
- Exercícios: `.exercicio` + `.qsolution` (um passo por dica); com itens a, b, c → `.pagebypage`; trechos que resolvem um exercício ficam em `.qgate`.

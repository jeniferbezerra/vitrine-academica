# Vitrine Acadêmica & Religiosa

Vitrine estática gerada por script Python. Sem banco de dados, sem servidor, sem dependências externas.

## Estrutura

```
vitrine_academica/
├── obras.json       ← dados de todas as obras (edite aqui)
├── gerar_site.py    ← script Python que gera o site
├── index.html       ← site final (gerado automaticamente)
└── README.md
```

## Como usar

### 1. Adicionar ou editar obras

Abra `obras.json` em qualquer editor de texto e edite a lista `"obras"`.
Cada obra tem os seguintes campos:

| Campo          | Tipo      | Obrigatório | Descrição                              |
|----------------|-----------|-------------|----------------------------------------|
| `id`           | número    | sim         | Identificador único                    |
| `categoria`    | texto     | sim         | Ex: "Filosofia", "Teologia"            |
| `titulo`       | texto     | sim         | Título da obra                         |
| `autor`        | texto     | sim         | Nome do autor                          |
| `ano`          | número    | não         | Ano de publicação (negativo = a.C.)    |
| `descricao`    | texto     | sim         | Resumo da obra (2–4 frases)            |
| `link_ler`     | URL       | sim         | Link para leitura gratuita ou prévia   |
| `link_comprar` | URL       | sim         | Link para compra (Amazon, livraria...) |
| `destaque`     | booleano  | não         | `true` destaca o card com borda dourada|

### 2. Regenerar o site

Com Python 3 instalado, execute no terminal:

```bash
python3 gerar_site.py
```

O script:
- Lê e valida `obras.json`
- Avisa sobre campos faltando ou URLs mal formadas
- Gera `index.html` atualizado

### 3. Visualizar

Abra `index.html` no navegador. Não precisa de servidor.

### 4. Publicar (hospedagem gratuita)

**GitHub Pages:**
1. Crie um repositório no GitHub
2. Faça upload dos arquivos
3. Ative GitHub Pages em Settings → Pages

**Netlify:**
1. Acesse netlify.com → "Deploy manually"
2. Arraste a pasta do projeto

---

## Categorias disponíveis

As categorias têm cores associadas no `gerar_site.py` (dicionário `CORES_CATEGORIA`).
Para adicionar uma nova categoria com cor própria, inclua uma linha no dicionário:

```python
"Minha Categoria": ("cat-minha", "Minha Categoria"),
```

E adicione o CSS correspondente em `gerar_site.py` dentro do bloco `<style>`:

```css
.cat-minha { background: #EEF; color: #336; }
```

---

Gerado com Python 3 · Sem dependências externas

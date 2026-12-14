# Bázico + NV Assessoria — apresentação animada

Abra `Bazico-NV-apresentacao.html` em qualquer navegador (arquivo único, funciona offline).

**Controles:** → / espaço / clique avança · ← volta · F tela cheia · P modo automático (8 s por slide) · deslizar no celular.

## Regerar
Os scripts em `_fonte/` recortam os PNGs originais (1920×1080) em camadas e montam o HTML. Precisam de Python com `pillow` e `numpy`.

```
python _fonte/build.py ./assets        # fundo limpo + camadas (lê os PNGs de SRC em regions.py)
python _fonte/page.py ./assets Bazico-NV-apresentacao.html
```

- `regions.py`: caixa de cada elemento por slide
- `page.py` → `SPEC`: tipo de animação e atraso de cada elemento
- `template.html`: estilos, transições e navegação

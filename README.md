# pySolex-Foccus

<img src="pySolex_Foccus.png" width="128" alt="pySolex-Foccus icon">

Assistente de **foco e alinhamento** do espectroheliógrafo **Sol'Ex**, em forma de script para o **SharpCap** (IronPython).

O script captura quadros da visualização ao vivo e mede, em tempo real:

| Medida | O que indica |
|---|---|
| Largura das linhas espectrais (eixo espectral) | foco da objetiva da câmera (125 mm) |
| Largura dos riscos de poeira da fenda (eixo da fenda) | foco da colimadora (80 mm) e astigmatismo |
| Largura da borda do Sol (limbo no meio da fenda) | foco do telescópio |
| Espessura da imagem da fenda em ordem 0 | foco da câmera sem a dispersão da rede |

As medidas aparecem em gráficos e em **curvas em V** (largura × tempo enquanto se gira o foco);
o mínimo de cada curva indica o melhor foco. O diagnóstico em texto diz o que ajustar.

## Requisitos
- SharpCap 4.x **Pro** (scripting)
- Câmera monocromática compatível com o SharpCap (testado com QHY183M)

## Instalação
1. Baixe `pySolex_Foccus.py` (o ícone já vem embutido no script).
2. No SharpCap: **Scripting → Run Script…** e escolha o arquivo.
3. Clique no botão **pySolex-Foccus** na barra do SharpCap.
   Para carregá-lo sempre: **File → SharpCap Settings → Startup Scripts**.

## Uso resumido
1. Sol parado na fenda, linha Hα no centro da ROI, sem saturar. **▶ Iniciar**.
2. **Zerar** e gire devagar o foco da câmera, atravessando o melhor ponto: o mínimo da curva azul é o foco.
3. Se os mínimos das linhas (azul) e da poeira (laranja) não coincidirem, ajuste a colimadora e repita.
4. Leve o limbo ao meio da fenda, **Zerar** e gire o foco do telescópio: o mínimo da curva vermelha é o foco.
5. **Modo Ordem 0** (rede como espelho): mede a espessura da imagem da fenda.

## Parâmetros padrão (editáveis na janela)
Pixel 2,4 µm, binning 2, fenda 7 µm, colimadora 80 mm, objetiva 125 mm, rede 2400 l/mm, focal do telescópio 500 mm.

## Autoria
© 2026 **Prof. Dr. Luis Humberto C. Andrade** e **Sandro Marcio Lima** — Grupo de Espectroscopia Óptica e Fototérmica (GEOF),
Universidade Estadual de Mato Grosso do Sul (UEMS), Dourados-MS, Brasil.

Programa desenvolvido com o auxílio da inteligência artificial **Claude (Anthropic)**.

Licença MIT (ver `LICENSE`).

---
*English:* pySolex-Foccus is a SharpCap (IronPython) script that measures, live, the width of spectral lines,
slit dust lines and the solar limb to guide focusing and alignment of a Sol'Ex spectroheliograph.
Developed by L. H. C. Andrade and S. M. Lima with the assistance of Claude (Anthropic).

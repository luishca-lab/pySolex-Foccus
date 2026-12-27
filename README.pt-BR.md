# pySolex-Foccus
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25307562.svg)](https://doi.org/10.5281/zenodo.25307562)

[English](README.md) · [Français](README.fr.md) · [Italiano](README.it.md) · **Português**

<img src="pySolex_Foccus.png" width="128" alt="pySolex-Foccus icon">

Assistente de **foco e alinhamento** do espectroheliógrafo **Sol'Ex**, em forma de script para o **SharpCap** (IronPython).
A janela está disponível em **inglês, francês, italiano e português** (seletor de idioma na própria janela).

<img src="window_pt.png" width="850" alt="Janela do pySolex-Foccus">

*Janela desenhada com dados simulados.*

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
1. Baixe `pySolex_Foccus.py` (clique no arquivo e depois em *Download raw file*). O ícone já vem embutido.
2. No SharpCap: **Scripting → Run Script…** e escolha o arquivo.
3. Clique no botão **pySolex-Foccus** na barra do SharpCap.
   Para carregá-lo sempre: **File → SharpCap Settings → Startup Scripts**.

## Uso resumido
1. Sol parado na fenda, linha Hα no centro da ROI, sem saturar. **▶ Iniciar**.
2. **Zerar histórico** e gire devagar o foco da câmera, atravessando o melhor ponto: o mínimo da curva azul é o foco.
3. Se os mínimos das linhas (azul) e da poeira (laranja) não coincidirem, ajuste a colimadora e repita.
4. Leve o limbo ao meio da fenda, **Zerar histórico** e gire o foco do telescópio: o mínimo da curva vermelha é o foco.
5. **Modo Ordem 0** (rede como espelho): mede a espessura da imagem da fenda.

## Parâmetros padrão (editáveis na janela)
Pixel 2,4 µm, binning 2, fenda 7 µm, colimadora 80 mm, objetiva 125 mm, rede 2400 l/mm, focal do telescópio 500 mm.

## Histórico
**v1.7.1**
- janela em inglês, francês, italiano e português;
- corrigido o erro que o SharpCap mostrava ao fechar a janela durante uma medida;
- *Parar* responde mais rápido; as instruções da janela podem ser roladas em telas pequenas;
- README em inglês, francês e italiano; o script agora pode ser baixado diretamente.

**v1.6.2** – primeira versão pública (só em português).

## Autoria
© 2026 **Prof. Dr. Luis Humberto C. Andrade** e **Sandro Marcio Lima** — Grupo de Espectroscopia Óptica e Fototérmica (GEOF),
Universidade Estadual de Mato Grosso do Sul (UEMS), Dourados-MS, Brasil.

Programa desenvolvido com o auxílio da inteligência artificial **Claude (Anthropic)**.

Licença MIT (ver `LICENSE`).

## Como citar
Andrade, L. H. C.; Lima, S. M. *pySolex-Foccus: focus and alignment assistant for the Sol'Ex spectroheliograph* (v1.7.1).
Zenodo, 2026. https://doi.org/10.5281/zenodo.25307562

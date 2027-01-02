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
| Largura das linhas espectrais (eixo espectral) | foco da objetiva da câmera |
| Largura dos riscos de poeira da fenda (eixo da fenda) | foco da colimadora e astigmatismo |
| Largura da borda do Sol (limbo no meio da fenda) | foco do telescópio |
| Espessura da imagem da fenda em ordem 0 | foco da câmera sem a dispersão da rede |

As medidas aparecem em gráficos e em **curvas em V** (largura × tempo enquanto se gira o foco);
o mínimo de cada curva indica o melhor foco. O diagnóstico em texto diz o que ajustar.

## Requisitos
- SharpCap 4.x **Pro** (scripting)
- Câmera monocromática compatível com o SharpCap (testado com QHY183M)

## Instalação
> **⬇ Baixar:** abra [pySolex_Foccus.py](https://github.com/luishca-lab/pySolex-Foccus/blob/main/pySolex_Foccus.py) e clique no ícone **Download raw file** (seta para baixo, no alto à direita).

1. Baixe `pySolex_Foccus.py` (link acima). O ícone já vem embutido.
2. No SharpCap: **Scripts → Executar Script…** e selecione o arquivo. **A janela abre sozinha.**
3. O botão **pySolex-Foccus** também aparece na barra do SharpCap, para abrir a janela de novo. Se não o vir, procure atrás
   da setinha no fim da barra.
   Para carregar sempre: **Arquivo → Configurações do SharpCap → Scripts de inicialização** (desmarque *Abrir esta janela
   ao rodar o script* se quiser só o botão).

## Uso resumido
> Nunca olhe o Sol pelo telescópio nem pela luneta-guia sem filtro.

**Antes de começar**
- **ROI:** mais alta que a da captura (cerca de 240 linhas em bin 1), para incluir linhas espectrais finas.
- **Exposição:** menor que a da captura. O contínuo não pode saturar.
- **Distâncias focais:** digite as do seu colimador, lente da câmera e telescópio. Elas ficam gravadas.

1. Sol parado na fenda, linha Hα no centro da ROI. Clique em **▶ Iniciar**.
2. Clique em **Zerar histórico** e gire devagar o **foco da câmera**, passando pelo melhor ponto: o mínimo da curva azul é
   o foco.
3. Se os mínimos das linhas (azul) e da poeira (laranja) não coincidirem, ajuste o **colimador** e repita.
   Sem poeira visível na fenda, o script não consegue avaliar o colimador.
4. Foco do **telescópio**: mova o Sol ao longo da fenda até uma borda ficar perto do meio do quadro e
   - **à mão:** clique em **Zerar histórico**, gire o foco e procure o mínimo da curva vermelha; ou
   - **com motor:** use o autofoco (abaixo).
5. O **modo Ordem 0** (rede como espelho) mede a espessura da imagem da fenda.
6. Clique em **■ Parar** e feche a janela antes de rodar um script de varredura, como o
   [pySolex-Scan](https://github.com/luishca-lab/pySolex-Scan).

## Autofoco do telescópio
Precisa de um focalizador motorizado conectado ao SharpCap, já perto do foco.

<img src="window_autofocus.png" width="700" alt="Autofoco do telescópio">

1. Clique em **■ Parar** e confira *Passo*, *Pontos*, *Quadros/ponto* e *Folga* (em passos do focalizador).
2. Clique em **▶ Autofoco do telescópio**. O script mostra o curso que o motor vai percorrer e **pede confirmação**.
3. Ele mede o limbo em cada ponto, sempre no mesmo sentido, e para no mais nítido.

- **■ Parar** interrompe. O motor nunca sai do curso que você confirmou.
- Se o resultado não for melhor que o inicial, o focalizador volta à posição inicial.
- *Passo*: se a curva ficar plana, aumente; se a borda sumir nas pontas, diminua. A *Folga* deve ser maior que a folga real
  do seu focalizador (grande no foco por espelho).
- Com turbulência forte, use mais quadros por ponto.

> **Função nova, por enquanto testada só em simulação.** Na primeira vez fique ao lado do telescópio e comece com um curso
> pequeno.

## Parâmetros padrão (editáveis na janela)
Editáveis na janela e gravados: pixel, binning, fenda 7 µm, colimador 80 mm, lente da câmera 125 mm, distância focal do
telescópio 500 mm, seeing 3″ e os valores do autofoco. Fixos no início do script (`DEFAULTS`): rede 2400 linhas/mm e ângulo
de difração 38° (Sol'Ex).

## Histórico
**v1.8.0**
- **Autofoco do telescópio** com focalizador motorizado conectado ao SharpCap.
- A janela abre sozinha ao rodar o script, e só uma fica aberta.
- *Parar*: o formato de saída original do SharpCap é conferido depois de restaurado, com aviso se não for possível.
- Novos campos para as distâncias focais do colimador e da lente da câmera; os valores ficam gravados.
- Avisos mais claros sobre a altura da ROI, a exposição e a borda do Sol.
- O gráfico do limbo agora compara com o melhor limbo visto.
- Corrigido: a janela dizia que tudo estava perto do melhor foco mesmo sem a borda do Sol para verificar o telescópio.
- Agradecimentos a **K. M. Harrison** pelos testes da v1.7.1 e pelas sugestões.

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
Andrade, L. H. C.; Lima, S. M. *pySolex-Foccus: focus and alignment assistant for the Sol'Ex spectroheliograph* (v1.8.0).
Zenodo, 2027. https://doi.org/10.5281/zenodo.25307562

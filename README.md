# Semáforo inteligente com visão computacional

![Python](https://img.shields.io/badge/Python-OpenCV-blue)
![Arduino](https://img.shields.io/badge/Arduino-embarcado-00979D)
![PIBIC](https://img.shields.io/badge/PIBIC-2018%2F2019-orange)

Duas câmeras observam um cruzamento, contam os veículos em cada via e **reconhecem viaturas de polícia e ambulâncias**. Um Arduino abre o sinal para a via com prioridade ou com mais carros. Projeto de iniciação científica (PIBIC, CEFET-MG Araxá, 2018/2019).

![Reconhecimento nas duas câmeras](images_projeto/Funcionando_reconhecendo.png)

## Problema

Cerca de **50% do tempo de viagem nas grandes cidades e 30% do consumo de combustível** acontecem parados em semáforos (DENATRAN, 1979). Semáforos de tempo fixo abrem o verde mesmo para uma via vazia e fazem ambulâncias e viaturas esperarem como qualquer carro.

## Solução

```
câmera 1 ─┐                                         ┌─► semáforo 1
          ├─► detecta veículos (Viola-Jones / Haar) ─► reconhece prioridade (LBPH) ─► decisão ─► Arduino ─┤
câmera 2 ─┘                                         └─► semáforo 2
```

1. **Detecção:** um classificador em cascata (Viola-Jones) encontra os veículos em cada quadro das duas câmeras.
2. **Reconhecimento:** cada veículo recortado passa por um modelo **LBPH** (Local Binary Patterns Histograms) treinado com imagens de 4 classes: polícia, ambulância e dois tipos de carro comum.
3. **Decisão**, a cada quadro:
   - veículo prioritário (polícia ou ambulância) numa via → verde para ela;
   - sem prioridade → verde para a via com **mais carros**;
   - cruzamento vazio → ciclo normal.
4. **Atuação:** o Python envia o comando pela serial e o Arduino comanda os dois semáforos.

Validado numa maquete com carrinhos em escala, duas webcams e semáforos de LED:

![Maquete de testes](images_projeto/maquete_de_testes.png)

## Resultados

Avaliação do classificador com **validação cruzada leave-one-out** sobre as 83 imagens do projeto (cada imagem é testada por um modelo treinado com todas as outras). Script em [`avaliacao/avalia_lbph.py`](avaliacao/avalia_lbph.py).

| Métrica | Resultado |
|---|---|
| Acurácia nas 4 classes | **98,8%** (82 de 83) |
| Prioritário × comum (o que decide o semáforo) | **100%**: as 20 viaturas e ambulâncias reconhecidas, nenhum carro comum confundido com prioritário |
| Único erro | um carro azul classificado como vermelho, o que não muda a decisão do semáforo |
| Tempo por reconhecimento | **~5 ms**, compatível com vídeo em tempo real |

Na maquete, o protótipo reconheceu os veículos em tempo real e liberou a via correta, inclusive com viaturas e ambulâncias nas duas câmeras ao mesmo tempo (imagem acima).

## Limitações

- **Base pequena e controlada:** 83 imagens de carrinhos na mesma maquete. A acurácia acima é otimista e não representa trânsito real.
- **Sensível à iluminação:** a etapa de reconhecimento de prioritários varia com a luz ambiente, como observado nos testes.
- **A redução do tempo de espera não foi medida em números**, apenas observada na maquete.
- O reconhecimento é pela aparência do carro, não por sirene ou giroflex.

**Como faria hoje:** um detector moderno (ex.: YOLO) treinado em imagens reais de trânsito, e uma simulação (ex.: SUMO) para medir a queda no tempo de espera em relação ao semáforo de tempo fixo.

## Estrutura

```
Programa final/
├── ControleDeTrafegoFinal.py   # detecção, reconhecimento, decisão e envio ao Arduino
├── cas1.xml, cars.xml          # cascatas Haar para detectar veículos
└── data/                       # 83 imagens rotuladas (polícia, ambulância, carro vermelho, carro azul)
Arduino_Embarcado/              # firmware dos dois semáforos
avaliacao/avalia_lbph.py        # validação do classificador
images_projeto/                 # maquete, ligação do Arduino e funcionamento
```

## Como rodar

```bash
pip install -r requirements.txt

# avaliar o classificador (não precisa de câmera nem Arduino)
python avaliacao/avalia_lbph.py "Programa final/data"

# sistema completo: 2 webcams + Arduino na porta definida em ControleDeTrafegoFinal.py
cd "Programa final" && python ControleDeTrafegoFinal.py
```

## Referências

- DENATRAN. *Manual do semáforo*. Ministério da Justiça, 1979.
- Viola, P.; Jones, M. *Rapid Object Detection using a Boosted Cascade of Simple Features*. IEEE CVPR, 2001.
- Ahonen, T.; Hadid, A.; Pietikäinen, M. *Face description with local binary patterns*. IEEE TPAMI, 2006.

# OnionSkin

Controle flutuante no palco que define quantos quadros vizinhos aparecem translúcidos: laranja para antes, cobalto para depois.

- Cores fixas e semânticas: `onion-prev` (laranja) e `onion-next` (cobalto). Diferem em matiz E luminosidade, para quem tem daltonismo.
- O vizinho mais próximo usa `opacity-onion` (0.45); cada quadro mais distante perde 0.15.
- Padrão: 1 antes, 1 depois. Máximo 3 de cada lado.
- Fica no canto superior esquerdo do palco, ao lado do toggle de referência. Nunca cobre a folha.

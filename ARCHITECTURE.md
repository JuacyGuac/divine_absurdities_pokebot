```mermaid
flowchart LR
    S[Showdown server] <-->|websocket| P[poke-env Player<br/>MixedStrategyPlayer]
    P -->|live Battle| B[Belief sampler<br/>UsageDB + revealed info]
    U[(Smogon usage stats)] --> B
    T[(Own team sets<br/>set_index)] --> W
    B -->|K sampled opponent sets| W[SimState builder<br/>K hypothetical universes]
    W --> R[Turn resolver<br/>order, damage, switches, end-of-turn]
    C[Node bridge:<br/>@smogon/calc] <-->|damage queries| R
    R --> H[Utility heuristic]
    H --> M[Payoff matrix<br/>averaged over K universes]
    M --> L[LP solver<br/>mixed strategy]
    L -->|chosen move or switch| P
```

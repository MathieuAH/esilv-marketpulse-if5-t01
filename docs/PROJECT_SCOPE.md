# Cahier des charges initial — MarketPulse

## Équipe et rôles
- Dépôt : `https://github.com/MathieuAH/esilv-marketpulse-if5-t01`
- Membres : Lucas (`Luc4sESILV`), Mathieu, Cyril, William
- Statut de validation : En attente de validation instructeur

## Question financière
Comparer deux instruments financiers distincts à un indice de référence commun sur une période identique afin d'évaluer la performance relative et la résilience face au marché.

## Univers et tickers
- Indice de référence : `[S&P 500 / NASDAQ / CAC 40]`
- Instrument A : `[Ticker hors AAPL]`
- Instrument B : `[Ticker hors AAPL]`
- Source principale : Yahoo Finance (`yfinance`) ; Bloomberg soumis aux accès autorisés (`LIVE` ou `APPROVED_SAMPLE`)

## Période, fréquence et données manquantes
- Historique cible : 1 an, fréquence journalière (`1d`)
- Alignement strict sur les dates communes ; exclusions/messages explicites si données manquantes ou indisponibles

## KPI, graphiques et interactions
- KPI : rendements cumulés, écarts de performance vs benchmark (points de pourcentage)
- Graphique : comparaison normalisée Base 100
- Interactions : sélection de séries/métriques et gestion explicite des erreurs

## Backlog et gouvernance Git
- Branchement : `feature/issue-<N>-<slug>` depuis `main`
- PR liée à l'Issue (`Closes #<N>`), revue obligatoire par un membre distinct avant merge

## Reproductibilité et risques
- Installation : `python3 -m venv .venv && source .venv/bin/activate && python -m pip install -r requirements.txt`
- Contrôles : `ruff check .`, `ruff format --check .`, `pytest -q`
- Risques : indisponibilité fournisseur externe (fallback cache/fixture hors ligne), secrets interdits dans Git

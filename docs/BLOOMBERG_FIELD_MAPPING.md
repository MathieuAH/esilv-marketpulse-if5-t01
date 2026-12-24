# MarketPulse · Correspondance des champs Bloomberg

## Mode retenu et provenance

Pour l’[issue #9](https://github.com/MathieuAH/esilv-marketpulse-if5-t01/issues/9),
le module `src/data/bloomberg_provider.py` lit un fichier JSON local en mode
`APPROVED_SAMPLE`. Il ne contacte aucun service et ne demande aucun identifiant de connexion.

| Mode | Libellé de `get_bloomberg_label` | Utilisation |
| --- | --- | --- |
| `APPROVED_SAMPLE` | `Bloomberg stage - APPROVED_SAMPLE` | Lecture d’un échantillon autorisé, hors ligne. |
| `LIVE` | `Bloomberg - LIVE` | Libellé réservé à une véritable connexion Bloomberg. La connexion réseau reste hors du périmètre de cette version. |

Le libellé décrit la source utilisée. Appeler `get_bloomberg_label("LIVE")` ne démarre
aucune session. Tout autre mode, y compris `live` en minuscules, déclenche une `ValueError`.

Avant d’utiliser un échantillon réel, vérifier son autorisation et conserver sa provenance,
sa date d’extraction et sa période de couverture. Le code ne peut pas attester de cette
autorisation. Placer le fichier local dans `data/raw/`, déjà exclu par `.gitignore`.
Ne publier ni données sous licence, ni clé d’API, ni secret.

## Du JSON au schéma commun

Le format d’entrée suit le guide MarketPulse, pages 6 et 7. Les clés ci-dessous sont celles
du **fichier intermédiaire du projet**. Un export utilisant d’autres colonnes doit être
converti au préalable.

La racine du fichier contient une liste `series`. Le chargeur sélectionne une seule série
par correspondance exacte de `provider_identifier`, puis lit sa liste `observations`.
Si la racine précise `access_mode`, sa seule valeur admise ici est `APPROVED_SAMPLE`.

| Entrée | Sortie MarketPulse | Règle |
| --- | --- | --- |
| `observation_date` | `date` | Date de séance au format `YYYY-MM-DD`. |
| Argument `canonical_ticker` | `ticker` | Symbole interne non vide, sans espaces aux extrémités. |
| `open_value` | `open` | Prix d’ouverture, nombre fini. |
| `high_value` | `high` | Plus haut de la séance, nombre fini. |
| `low_value` | `low` | Plus bas de la séance, nombre fini. |
| `close_value` | `close` | Prix de clôture, nombre fini. |
| `volume_value` | `volume` | Volume entier positif ou nul. |

Le fournisseur garde l’identifiant externe dans la couche de données.
`data.schema.normalize_records` valide les valeurs, convertit les prix en `float`
et les volumes en `int`, puis trie les lignes par date croissante. Aucun champ manquant
n’est remplacé par zéro. Le fichier `data/sample/offline_fixture.json` contient déjà des
lignes au format commun et suit une structure différente.

## Exemple reproductible hors ligne

Les valeurs et le symbole ci-dessous sont fictifs. Cet exemple sert uniquement à tester
le format. Il ne prouve aucune approbation et ne provient pas d’une connexion Bloomberg.

Pour un essai manuel, enregistrer ce contenu dans `data/raw/demo.json` en créant le
dossier au besoin. Les tests automatisés créent leurs propres fichiers temporaires.

```json
{
  "series": [
    {
      "provider_identifier": "DEMO US Equity",
      "observations": [
        {
          "observation_date": "2026-01-02",
          "open_value": "100.5",
          "high_value": 105,
          "low_value": 99,
          "close_value": 103,
          "volume_value": "1200"
        }
      ]
    }
  ]
}
```

Depuis la racine du dépôt sous Linux ou WSL, ouvrir `PYTHONPATH=src python` et exécuter
le code suivant dans l’interpréteur Python.

```python
from pathlib import Path

from data.bloomberg_provider import load_approved_sample_series

rows = load_approved_sample_series(
    sample_path=Path("data/raw/demo.json"),
    provider_identifier="DEMO US Equity",
    canonical_ticker="DEMO",
)
print(rows[0])
```

La première ligne obtenue est la suivante.

```python
{
    "date": "2026-01-02",
    "ticker": "DEMO",
    "open": 100.5,
    "high": 105.0,
    "low": 99.0,
    "close": 103.0,
    "volume": 1200,
}
```

## Erreurs et tests

Un chemin absent déclenche `FileNotFoundError`. Un JSON mal formé, une série introuvable
ou ambiguë, une liste d’observations vide, un champ manquant ou une valeur invalide
déclenchent `ValueError`. Le chargeur ne bascule jamais automatiquement sur un autre fournisseur.

Depuis la racine du dépôt, dans l’environnement Python du projet, lancer les tests ciblés.

```bash
python -m pytest -q tests/test_bloomberg_provider.py
```

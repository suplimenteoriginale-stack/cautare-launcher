# Texte „De ce împreună?” pentru pachetele de pe suplimenteoriginale.ro

- `_texte.json`: lista completă, cheie = id-urile produselor din pachet (sortate, unite cu „-”) → text.
- `<id-produs>.json`: generat din `_texte.json`, conține textele pachetelor în care apare produsul. Se publică la `https://suplimenteoriginale-stack.github.io/cautare-launcher/pachete/<id>.json`.
- Le citește codul din tema Gomag (blocul „Pagina produs: Pachete - caseta De ce împreună?”).

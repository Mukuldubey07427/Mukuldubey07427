# Mukul's GitHub Profile README project

## Before publishing
1. Replace the temporary `portrait-art.txt` with ASCII rows generated from your photo (we will do this after you attach the photo).
2. Add your exact LinkedIn URL in `README.md` and the `LinkedIn` link in the hero renderer if desired.
3. Confirm repository names and descriptions in `scripts/render_readme_cards.py` match your live repositories.
4. Create a **public** GitHub repository named exactly `Mukuldubey07427` and upload the contents of this folder to its root.
5. In the repository, open Settings → Actions → General → Workflow permissions and allow read/write access.
6. Open Actions → Update profile art → Run workflow.

## Local generation
Python 3.9+; no pip packages required:

```bash
python scripts/fetch_contributions.py
python scripts/render_readme_cards.py
```

The contribution scraper depends on GitHub's public contribution-calendar HTML. If GitHub changes its markup or rate-limits the request, the workflow will fail visibly and can be rerun later.

## Generated cards
Expected output: 14 SVGs in `cards/` (hero, heatmap, activity, three tiles, two title cards, six repository cards).

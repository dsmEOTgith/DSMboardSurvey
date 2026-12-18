# DSM Church Member Survey — Version 5 (Audio Visual & Website Committee)

For **Houston Debre Selam Medhane Alem Ethiopian Orthodox Tewahedo Church**.

## What changed

- **12 sections**, including the New Church Building Committee, the new Audio Visual and Website Committee, and Overall Church Administration.
- Each section has **one combined rating statement** and an **optional written feedback / explanation** field. The Audio Visual and Website Committee statement covers sound systems, televisions, projectors, worship presentations, website upkeep, technical support and online updates.
- All member-survey labels, statements, and committee feedback fields support **English / አማርኛ**.
- Existing member priorities and general comments are retained.
- Admin Analytics includes a committee feedback viewer, keyword chart, and CSV export.
- Data is stored in SQLite and keeps historical responses. The admin dashboard **separates** the current condensed questionnaire from the old detailed questionnaire so their averages are not mixed.
- Uses `width="stretch"` rather than deprecated `use_container_width` and retains larger font styles.

## Update your existing Windows installation

1. **Stop Streamlit** in your terminal with Ctrl+C.
2. **Make a backup copy of `church_survey.db`** from your existing app folder.
3. Replace **only** your existing `app.py` with the new one provided here. Keep your existing `church_survey.db` and `.streamlit/secrets.toml` in place.
4. Install or update requirements if needed:

```powershell
python -m pip install -r requirements.txt
```

5. Start:

```powershell
streamlit run app.py
```

The app creates a `section_feedback` table and adds `survey_version` to existing response records without deleting any data. Existing records will be labelled `legacy_detailed`.

> **Important:** the *new condensed survey ratings* do not mean exactly the same thing as older ratings for three or six separate questions, so their summaries should be reviewed separately. Choose the questionnaire version in Admin Analytics.

## First-time setup

Create `.streamlit/secrets.toml` with a **strong secret password**:

```toml
ADMIN_PASSWORD = "your-private-strong-password"
```

The file `secrets.toml.example` is only a template; do not publish your real `secrets.toml`.

## SQLite data files

- `church_survey.db` stores submissions, ratings, and optional comments.
- The DB file is located **next to `app.py`**. Existing installations should continue using the same file.
- New database table: `section_feedback(response_id, section, feedback)`.
- New field: `responses.survey_version` (`condensed_v4` or `legacy_detailed`).

## Privacy / deployment notes

- The app does **not** request member names or emails. Optional demographic selections and free text may still contain identifying information if respondents choose to share it; handle exports carefully.
- The app does not implement a one-response-per-member check or bot protection, so public deployment should include additional controls.
- SQLite should only be used where database files persist. Streamlit Community Cloud deployments may lose locally saved responses when restarting. Use Supabase or another persistent database for a public church-wide deployment.
- Use HTTPS, a strong admin password, limited administrator access, and regular backups before public use.

## Contents

- `app.py` — updated bilingual Streamlit application.
- `requirements.txt` — install dependencies.
- `.streamlit/secrets.toml.example` — example local configuration.
- `README.md` — instructions.

## Updating from Version 4 to Version 5

- **Replace only `app.py`** to preserve your existing `.streamlit/secrets.toml` and `church_survey.db`.
- If you use the ZIP as a new folder, **copy `church_survey.db` and `.streamlit/secrets.toml` from your existing application**. Do not copy the example secrets file over your real credentials.
- The survey has **12 ratings** in English and Amharic. All 12 also have optional free-text feedback fields.
- The new section appears automatically in the Admin Analytics section performance chart, committee-specific feedback viewer, and CSV exports.
- The existing survey version storage identifier remains `condensed_v4` **deliberately** for comparability with earlier condensed survey responses. Earlier survey submissions have no rating for the newly added committee; only later responses contribute to its average.
- Do not modify or delete the existing SQLite file; it will be used automatically.

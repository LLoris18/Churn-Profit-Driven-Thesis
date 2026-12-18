# Registro delle decisioni

Scelte metodologiche e sui dati prese durante la tesi, con data e motivo. Il codice in `src/` applica queste regole; ogni nuova decisione si aggiunge alla tabella della sezione 2.

## 1. Dataset e regole di preparazione

Dati controllati l'11/11/2026 (`results/data_audit.md`, `results/data_manifest.json`).

| Dataset | Ruolo | File | Righe × colonne | Target / esito | Durata |
| --- | --- | --- | --- | --- | --- |
| IBM Telco (Kaggle, blastchar) | Caso principale | `WA_Fn-UseC_-Telco-Customer-Churn.csv` | 7.043 × 21 | `Churn` Yes 26,5% | `tenure` 0-72 mesi, mediana 29 |
| Iranian Churn (UCI 563) | Controllo, piccolo | `Customer Churn.csv` | 3.150 × 14 (300 duplicati) | `Churn` 1 = 15,7% | `Subscription  Length` 3-47, mediana 35 |
| Cell2Cell (Kaggle, jpacse) | Controllo, il più grande | `cell2celltrain.csv` | 51.047 × 58 | `Churn` Yes 28,8% | `MonthsInService` 6-61, mediana 16 |
| Cell2Cell holdout | **Non usato** | `cell2cellholdout.csv` | 20.000 × 58 | `Churn` vuoto in tutte le righe | — |
| Hillstrom MineThatData | Uplift | `hillstorm_no_indices.csv` (da .csv.gz) | 64.000 × 12 | `segment` 3 bracci ~33%; `visit` 14,7%, `conversion` 0,9%, `spend` media 1,05 | — |
| Criteo Uplift | Eventuale test di scala | non scaricato | ~14 M | CC BY-NC-SA 4.0 | — |

KKBox escluso: la licenza della competizione non ne consente più l'uso.

**Regole di preparazione (decise 2026-11-11, completate 2026-11-30; i relatori hanno lasciato carta bianca):**

- Telco: `TotalCharges` → numero; le 11 celle vuote (clienti con `tenure` = 0) → 0.
  `customerID` non è una feature.
- Iranian: eliminare i 300 duplicati **prima** dello split. `Status` esclusa dai modelli principali
  (leakage), inclusa solo in un'analisi di sensibilità. Tenere `Age Group`, togliere `Age`.
  Non usato per la survival. `Customer Value` utilizzabile come CLV per cliente nell'EMPC (idea da valutare).
- Cell2Cell: solo il train; valori mancanti in 14 colonne (AgeHH1/2 909, PercChange* 367,
  MonthlyRevenue 156) → imputazione dentro la Pipeline. `RetentionCalls`,
  `RetentionOffersAccepted`, `MadeCallToRetentionTeam` escluse dai modelli principali,
  incluse solo nell'analisi di sensibilità. `MonthsInService` parte da 6 (troncamento a sinistra)
  → survival solo approssimata.
- Hillstrom: i 6.562 duplicati sono attesi e si tengono. Confronto principale Womens E-Mail vs
  No E-Mail, secondario Mens E-Mail vs No E-Mail; esito principale `visit`, secondario `conversion`.
- Survival (RQ4): Telco principale, Cell2Cell come controllo approssimato, non Iranian.
- Criteo: rimandato alla Fase 5, solo se serve (`download_data.py --criteo`, campione 10%).
- Licenze: i dati non si ridistribuiscono (li scarica lo script); nella tesi si cita l'origine.

Licenze di Telco e Cell2Cell da verificare prima della consegna.

## 2. Decisioni

| Data | Decisione | Motivo |
| --- | --- | --- |
| 2026-10-09 | Tema: churn profit-driven (preferito all'idea del lancio di nuovi prodotti) | Verifica oggettiva sui dati, vicino al corso e al relatore, letteratura solida |
| 2026-10-09 | Estensione: quando intervenire e con quale azione | Richiesta dello studente; collegata a "Beyond customer churn" del relatore |
| 2026-10-09 | Nessun vincolo di laurea ad aprile: tempo stimato circa 8 mesi | Qualità della tesi prioritaria |
| 2026-10-09 | LLM: Claude via API per gli esperimenti + replica con modello open locale | Riproducibilità |
| 2026-10-22 | Proposta al relatore in due versioni: A completa (chi, quando, quale azione); B ridotta (chi + azione con SHAP/LLM e simulazione; survival e uplift come sviluppi futuri) | Avere un piano di riserva se il tempo non basta |
| 2026-10-23 | Dataset: Telco (principale), Iranian e Cell2Cell (controllo), Hillstrom (uplift), Criteo (eventuale test di scala); KKBox escluso | Licenza KKBox scaduta |
| 2026-10-28 | Relatori approvano; si parte dalla raccolta dati | Indicazione del relatore |
| 2026-11-05 | Notion come documento unico di riferimento | I doc separati non si esportavano insieme |
| 2026-11-05 | Token Kaggle in `~/.kaggle/access_token` o `KAGGLE_API_TOKEN`, mai nel repo | Sicurezza |
| 2026-11-11 | Cell2Cell: solo `cell2celltrain.csv` | L'holdout non ha etichette |
| 2026-11-11 | Iranian: rimozione dei 300 duplicati prima dello split | Evitare che lo stesso cliente finisca in train e test |
| 2026-11-11 | Hillstrom: duplicati tenuti, esito principale `visit` | Duplicati attesi; `conversion` troppo rara (0,9%) |
| 2026-11-11 | Survival su Telco (e Cell2Cell approssimata), non su Iranian | Qualità della variabile di durata |
| 2026-11-30 | Telco: `TotalCharges` vuoto → 0 | Clienti senza addebiti (`tenure` = 0) |
| 2026-11-30 | Leakage: `Status` (Iranian) e tre variabili di retention (Cell2Cell) escluse dai modelli principali, testate in sensibilità | Prudenza; la differenza diventa un risultato |
| 2026-11-30 | Iranian: `Age Group` sì, `Age` no | Stessa informazione |
| 2026-11-30 | Hillstrom: Womens vs No E-Mail (principale), Mens vs No E-Mail (secondario) | Un trattamento per volta |
| 2026-11-30 | Criteo rimandato alla Fase 5 | Facoltativo, molto grande |
| 2026-11-30 | Tesi in italiano, citazioni autore-anno, LaTeX su Overleaf + Zotero (Better BibTeX) | Indicazione dei relatori |
| 2026-12-07 | La tesi si scrive in Word (`thesis/Tesi_Garzarella.docx`, stili + citazioni Zotero APA 7); conversione in LaTeX alla fine | Lo studente scrive più velocemente in Word |
| 2026-11-30 | Scrittura: si parte dal capitolo 1; assistente AI come revisore, non autore (vedi `ai_log.md`); citazioni solo da Zotero | Integrità e capacità di difendere il testo |

## 3. Domande aperte per il relatore

- [x] Lingua: italiano, citazioni autore-anno (2026-11-30)
- [ ] Pubblicazione del codice su GitHub?
- [x] Template: nessuno indicato; scheletro LaTeX proprio in `thesis/`
- [x] Uso dell'AI: dichiararlo in appendice, con registro in `ai_log.md`
- [ ] Frequenza e forma degli aggiornamenti
- [ ] Preferenza tra modello LLM commerciale via API e modello open locale

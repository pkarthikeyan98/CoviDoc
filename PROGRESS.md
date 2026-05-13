# CoviDoc — Project Progress

## Status: Final Year Project (FYP)

---

## Completed Features

### Authentication
- [x] Patient self-registration (Sign Up flow, 2-step)
- [x] Login for all roles (Doctor, Patient, System Admin)
- [x] JWT-based session management (1-hour expiry)
- [x] Forgot password via Gmail SMTP
- [x] Reset password via token link
- [x] Password hashing with bcrypt

### System Admin
- [x] Create / view / update / delete Doctor accounts
- [x] Create / view / delete Patient accounts
- [x] Filter/search doctors and patients

### Doctor
- [x] View assigned patients list with filtering
- [x] Create new consultation and upload X-ray
- [x] COVID-19 type classification (COVIDNext50 model)
- [x] Severity classification (COVIDNext50-Severity model)
- [x] GradCAM heatmap overlay for explainability
- [x] LLM insights via LangChain + Google Gemini (RAG)
- [x] View past consultations per patient
- [x] Export consultation as PDF (wkhtmltopdf)
- [x] Analytics dashboard with 7+ chart types (ApexCharts)
- [x] Edit account details and change password

### Patient
- [x] View consultation history
- [x] View consultation details (results, suggestions, X-rays)
- [x] Edit account details and change password
- [x] Delete account

### Infrastructure
- [x] SQLite database with SQLAlchemy ORM
- [x] Google Cloud Storage integration for X-ray uploads
- [x] ChromaDB vector store for Gemini RAG context
- [x] Docker + Docker Compose for production deployment
- [x] Nginx config for frontend production serving
- [x] Pre-trained `.pth` model weights

---

## In Progress / Partial

- [ ] Model training pipeline (`server/app/machine_learning/classification_models/train.py`) — code present, not integrated into the app UI
- [ ] `requirements2.txt` — secondary requirements file, purpose unclear

---

## Known Issues / Bugs

- Absolute paths in `.env` must be manually updated when moving to a new machine
- ML model files are not version-controlled — must be distributed out-of-band (Discord)
- PDF generation fails silently if `wkhtmltopdf` is not installed at the configured path
- GCS upload will fail if the GCP service key is missing or the bucket is inaccessible
- No refresh token mechanism — users are logged out after 1 hour with no auto-refresh

---

## Future Enhancements (Backlog)

- [ ] Refresh token support for longer sessions
- [ ] Multi-language support (i18n)
- [ ] Mobile responsive improvements
- [ ] Bulk patient import for admin
- [ ] Doctor-to-patient messaging
- [ ] Push notifications for new consultation results
- [ ] Model retraining pipeline UI
- [ ] Audit log for admin actions
- [ ] HTTPS / TLS in local dev (self-signed cert)
- [ ] Unit and integration test suite

---

## Tech Debt

- Route files in `controller/` lack consistent error handling patterns
- Some components mix business logic with UI (should be extracted to hooks or services)
- `requirements.txt` pins PyTorch to CUDA 11.8; CPU-only machines need `requirements2.txt` or manual install
- No input sanitisation beyond ORM-level escaping

---

## Milestones

| Date | Milestone |
|------|-----------|
| — | Project kickoff |
| — | Core auth system complete |
| — | ML pipeline integrated |
| — | LLM/Gemini integration complete |
| — | Docker deployment configured |
| — | FYP submission |

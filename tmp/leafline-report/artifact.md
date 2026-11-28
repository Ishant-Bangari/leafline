# Leafline report authoring contract

## Reference and evidence
- Retained reference: `C:\Users\ishan\OneDrive\Desktop\plant project\plant-care\tmp\leafline-report\Mini_Project_Report_Template.pdf`
- SHA-256: `4EA5B541FE8B538E021AA54408DB2E94DAB15C9A3C3778DD2832D8A68A35A2F0`
- PDF page count: 8 pages. The template itself lists the intended report sections and suggests an overall report pagination through page 18.
- Evidence: `pypdf` text extraction of all eight pages; source has no editable DOCX template slots. Visual rendering tools are unavailable in the bundled runtime, so precise source font, color, and margin measurements remain unresolved.

## Page system and style direction
- Create a new editable Word document based on the PDF's academic engineering-report structure; the PDF is a blank sample template, not a populated source report.
- A4 portrait, one column, generous academic margins; consistent page number footer and restrained green accent taken from the Leafline product identity.
- Use Word Title, Subtitle, Heading 1, Heading 2, Normal, Caption, and table header styles. No decorative rule beneath the main title.
- Cover sheet, certification sheet, project profile, abstract, acknowledgement, contents/lists, objectives, six numbered chapters, references, appendices.
- Use labeled blanks for student, roll number, guide, HOD, department, institute, and academic session. Do not attribute work to a specific person or institution.

## Section order and purpose
1. Cover page.
2. Certificate with signature placeholders.
3. Project profile and overview.
4. Abstract and keywords.
5. Acknowledgement with editable placeholders.
6. Table of contents, lists of figures/tables, abbreviations.
7. Project objectives.
8. Chapter 1 Introduction (background, problem, scope, organization).
9. Chapter 2 Literature Review and Problem Formulation (dataset context, existing approaches, gap).
10. Chapter 3 System Requirement Analysis (functional/non-functional requirements, platform/software).
11. Chapter 4 System Design and Architecture (architecture, data flow, database).
12. Chapter 5 Implementation and Evaluation (web app, API, model, measured results, limitations).
13. Chapter 6 Conclusion and Future Scope.
14. IEEE-style references.
15. Appendices with model classes, API summary, and setup overview.

## Project facts authorized for report
- Leafline is a React + TypeScript + Vite frontend with a FastAPI Python backend and a SQLite local database.
- The frontend supports account access, profile/farm information, saved crop entries, JPG/PNG upload or live camera capture, weather by searched or device location, and an English/Hindi farm adviser.
- Weather is provided by Open-Meteo. It is contextual information, not a disease forecast.
- Diagnosis endpoint accepts JPG or PNG (up to 10 MB) and uses the local saved model. It does not save uploaded photos.
- Model: ImageNet transfer-learned MobileNetV2, 160x160 RGB input, 15 PlantVillage classes over tomato, potato, and bell pepper. Training data: 20,638 images in the project extraction. Stratified train/validation/test split, class weighting, augmentation, then fine-tuning.
- Held-out PlantVillage test split: 3,096 images; accuracy 89.18%, macro-F1 88.26%. This is an internal controlled-dataset result, not field-photo accuracy.
- The adviser uses Gemini via the backend when configured and falls back to rules-based responses without a key. It receives text context such as farm profile, weather, conversation turns, and structured scan results; it does not receive the uploaded photo. Chat history is browser-session context, not persisted in the app database.
- Scan predictions, scores, and precautions are clues for follow-up, not confirmed diagnoses or chemical prescriptions. No disease forecasting claim.
- User has reported the application working during prior development conversations, but do not claim newly executed independent functional tests. Label test scenarios as validation cases where appropriate.
- Never include secrets, actual `.env` values, personal account data, or API keys.

## Intended new editable content
- Fill all report narrative slots from verified repository code, README, saved metrics, and cited primary/official sources.
- Leave author/supervisor/institution-specific slots as clear `[Enter ...]` text.
- Architecture and data-flow figures may be newly drawn, with captions and figure numbering.
- No existing package elements apply because the reference is PDF.

## Fidelity and correctness gates
- Preserve the sample's academic report structure, preliminary pages, objectives, lists, six-chapter progression, IEEE references, and appendices.
- Keep all model metrics tied to the held-out PlantVillage test set and state the field-domain limitation.
- Avoid invented deployment claims, crop prescriptions, measured response-time claims, test-pass claims, author identity, or institutional identity.
- Render the final DOCX to PNGs and inspect every page; fix page breaks, clipping, tables, figures, header/footer, and page numbering before delivery.

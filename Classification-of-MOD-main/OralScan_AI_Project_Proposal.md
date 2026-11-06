# OralScan AI: AI-Powered Mouth and Oral Disease Screening with Retrieval-Augmented Medical Information

**Project Proposal for International AI Competition**  
**Project Name:** OralScan AI  
**Project Lead:** Shahzaib Arain  
**Live Prototype:** https://huggingface.co/spaces/ShahzaibArain/OralScanAI

## 1. Project Overview & Problem Statement

Oral diseases can affect eating, speaking, comfort, and quality of life. Some visible conditions may go unnoticed, and people may delay professional dental care because of limited awareness, access barriers, cost, or uncertainty about symptoms. Image-based AI may help people understand when a visible finding could warrant further attention, while trustworthy educational information can help them prepare questions for a qualified dental professional.

**OralScan AI** is an AI-assisted oral-health education and screening prototype. It combines an image-classification model based on InceptionResNetV2 with a Retrieval-Augmented Generation (RAG) pipeline that searches medical question-and-answer content from the MedQuAD dataset. Sentence Transformers creates text embeddings, FAISS retrieves relevant passages, and a generative language model can use the retrieved context to produce accessible explanations. The prototype has a Gradio interface and is deployed on Hugging Face Spaces.

The system is intended for education and awareness only. It does not provide a confirmed diagnosis, prescribe medication, or replace examination by a dentist or doctor. Model predictions can be wrong, and the system requires rigorous validation before any clinical use.

## 2. Proposed Solution

The solution combines two components:

1. **Image-based classification:** An InceptionResNetV2 deep-learning model processes a user-uploaded oral image and returns a predicted class and model confidence scores.
2. **Medical information retrieval and question answering:** MedQuAD content is cleaned and divided into text chunks. Sentence Transformers converts the chunks into embeddings, and FAISS retrieves passages relevant to a user's question. A language model uses those passages to produce a readable answer.

The Gradio interface brings these components together so users can submit an image, view the model output, and ask educational follow-up questions. The interface should show a clear disclaimer and encourage professional assessment for persistent sores, unusual patches, lumps, bleeding, severe pain, or other concerning symptoms.

## 3. Objectives & Expected Outcomes

### Objectives

- Develop an accessible prototype for AI-assisted oral-health screening and education.
- Apply transfer learning with InceptionResNetV2 to classify the project's seven configured image classes.
- Build a RAG pipeline over the MedQuAD medical Q&A dataset.
- Retrieve relevant source passages using Sentence Transformers and FAISS.
- Generate context-aware, easy-to-understand answers using a language model.
- Support English and Roman Urdu responses where feasible.
- Evaluate classification and retrieval quality, document limitations, and improve the user experience.
- Demonstrate an end-to-end AI application from data preparation and model inference to a public web interface.

### Expected Outcomes

- A publicly accessible prototype hosted on Hugging Face Spaces.
- Image classification results with class scores.
- A searchable medical knowledge index and RAG-based educational question-answering workflow.
- A user-friendly Gradio interface.
- An evaluation report covering classification performance, retrieval relevance, response grounding, limitations, and future improvements.

No specific accuracy or clinical benefit is claimed in advance. Quantitative results will be reported only after evaluation on an appropriate held-out dataset.

## 4. Target Users

- Members of the public seeking general oral-health education.
- Students and researchers exploring computer vision, RAG, and healthcare AI.
- Educators demonstrating AI-assisted health-information tools.
- People preparing questions for a dentist or healthcare professional.

The prototype is not intended for autonomous clinical decisions, emergency triage, or treatment selection.

## 5. Key Features / Deliverables

### Current prototype capabilities

- InceptionResNetV2-based image classification configured for seven classes.
- Image upload and model inference.
- Visual display of prediction scores.
- MedQuAD-based text retrieval using Sentence Transformers and FAISS.
- Generative answers based on retrieved medical context.
- Gradio web interface.
- Public prototype deployment on Hugging Face Spaces.

### Planned improvements and deliverables

- Validate class labels against the dataset and trained model checkpoint.
- Report held-out accuracy, precision, recall, macro-F1, and a confusion matrix.
- Improve retrieval with top-k evaluation, source display, and relevance checks.
- Add safeguards for missing, weak, or irrelevant retrieved context.
- Improve English and Roman Urdu language handling.
- Add privacy-conscious file handling and a prominent medical disclaimer.
- Prepare technical documentation, a reproducible setup guide, and a final competition demonstration.

Image/video functionality, if enabled in a particular deployment, will be evaluated separately; a prediction from one video frame must not be treated as a validated video-level diagnosis.

## 6. Implementation Plan & Timeline

**Indicative six-week plan** (adjustable to competition deadlines):

| Week | Work | Deliverable |
|---|---|---|
| 1 | Review dataset structure, labels, licensing, and data quality; verify model checkpoint and preprocessing | Dataset and model audit |
| 2 | Evaluate image classifier on a held-out test set; calculate classification metrics | Baseline evaluation report |
| 3 | Clean MedQuAD content, remove empty/duplicate entries, chunk documents, and build embeddings and FAISS index | Reproducible retrieval pipeline |
| 4 | Connect retrieval to the language model; test grounding, source relevance, and fallback behaviour | RAG question-answering module |
| 5 | Refine Gradio UI, safety messaging, error handling, and privacy-conscious processing | Improved web prototype |
| 6 | Run end-to-end tests, document limitations, prepare demo and final competition report | Final demonstration and report |

## 7. Resources or Requirements

### Software and libraries

- Python 3.10 or 3.11 with compatible, pinned dependencies.
- PyTorch and torchvision.
- `timm` for the InceptionResNetV2 architecture.
- Pillow and/or OpenCV for image processing.
- NumPy and Matplotlib for numerical processing and visualisation.
- Sentence Transformers for text embeddings.
- FAISS for vector similarity search.
- Google Gemini API or another supported language-model endpoint.
- Gradio for the user interface.
- Git and Hugging Face Spaces for version control and deployment.

### Data and compute

- The project's oral-disease image dataset, with documented class mapping and permitted use.
- MedQuAD medical Q&A dataset, respecting its license and attribution requirements.
- A CPU-capable computer for development; a compatible GPU can accelerate training and evaluation.
- Secure API-key storage using environment variables or platform secrets.
- A held-out evaluation dataset that is not used during training or model selection.

## 8. Potential Challenges or Risks

- **Classification errors:** Lighting, blur, camera quality, image angle, and dataset imbalance may affect predictions.
- **Limited generalisation:** Training-set performance may not reflect performance on images from different people, devices, or settings.
- **Medical misinformation:** A language model can generate unsupported statements. Retrieval grounding, source display, careful prompting, and human review are important but do not eliminate this risk.
- **Retrieval mismatch:** MedQuAD may not contain a direct answer to every oral-health question. The system should acknowledge insufficient evidence instead of inventing an answer.
- **Dataset limitations:** Labels, class definitions, licensing, duplicates, and possible data leakage must be checked.
- **Privacy:** Oral images can be sensitive. Upload handling, retention, access, and disclosure should be reviewed before public use.
- **API and deployment reliability:** Rate limits, model availability, connectivity, memory limits, and hosting constraints may affect the service.
- **Clinical safety:** The system must not present predictions as confirmed diagnoses or prescribe treatment. Users should be directed to qualified professionals for medical concerns.

## 9. Evaluation Plan

### Image classification

- Accuracy on a held-out test set.
- Per-class precision and recall.
- Macro-F1 score.
- Confusion matrix.
- Review of class imbalance and likely failure cases.

### RAG system

- Relevance of retrieved passages for a prepared set of test questions.
- Whether generated answers are supported by retrieved text.
- Whether the system acknowledges insufficient evidence.
- Human review of factuality, readability, and language quality.
- Response latency and error rate.

The final report will state the dataset split, evaluation method, and measured results. Results will not be represented as clinical validation.

## 10. Ethical Considerations

The project will prioritise transparency, privacy, and responsible communication. The interface will explain that outputs are informational and experimental. It will not claim to replace a dentist or doctor. Before clinical deployment, further validation, expert review, privacy assessment, and relevant regulatory review would be required.

## 11. Conclusion

OralScan AI demonstrates how computer vision and retrieval-augmented language generation can be combined in an accessible oral-health education prototype. By pairing image classification with retrieval from a medical Q&A knowledge base, the project aims to make general information easier to access while clearly communicating uncertainty and the need for professional care. The next phase focuses on rigorous evaluation, stronger retrieval grounding, improved safeguards, and transparent documentation.

**Live prototype:** https://huggingface.co/spaces/ShahzaibArain/OralScanAI

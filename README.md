# MedSpatial — System Architecture and Workflow

**Document status:** Updated target-system architecture  
**Project:** MedSpatial — AI-Assisted 2D-to-3D Medical Imaging and Spatial Anatomy Visualization Platform  
**Architecture baseline:** Finalized folder structure and agreed product scope  
**Implementation status:** This document describes the intended system. It does not claim that the listed modules, models, workflows, or integrations are already implemented.

---

## 1. Purpose and Scope

MedSpatial is a multi-tenant, hospital-oriented SaaS platform for medical imaging, AI-assisted analysis, three-dimensional anatomical visualization, and reliable study/case records. A hospital is represented as an Organization. Users and records are associated with an organization, and access must be restricted to that organization's authorized members.

The platform is intended to support doctors and laboratory/imaging technicians through a structured workflow: medical imaging is uploaded and organized as a study, imaging data is validated and prepared, suitable AI pipelines generate segmentation outputs, derived anatomical surfaces are prepared for visualization, and relevant outputs can be reviewed and incorporated into reports.

MedSpatial is an assistive system. It does not autonomously diagnose patients, replace a qualified clinician, or make treatment decisions.

### 1.1 In-scope capabilities

1. General CT volumetric processing and segmentation pipeline.
2. General MRI volumetric processing and segmentation pipeline.
3. One focused organ- and/or disease-specific detection or classification capability. The exact target is **TBD** and will be selected after dataset, feasibility, and evaluation review.
4. Per-case model performance and processing metrics, where suitable reference data and measurements are available.
5. A context-aware AI assistant for doctors to help explain cases and MedSpatial outputs, with clear limitations and clinician oversight.
6. Hospital organization and user workflows for platform superadmins, organization administrators, doctors, and technicians.
7. Patient records as part of a hospital's study workflow. Patient login accounts are not required for the current scope.

### 1.2 Out of scope

- A complete hospital management information system.
- Billing, pharmacy, inventory, or unrelated ERP functionality.
- Student/teacher features.
- Dedicated imaging hardware or hardware procurement.
- Patient self-service authentication or a patient portal in the current scope.
- Autonomous diagnosis, treatment recommendations presented as definitive, or replacement of clinical judgment.
- Training foundation-scale imaging models from scratch.

### 1.3 Important implementation boundary

The three core imaging model systems are:
- **Model 1 — CT:** general CT volumetric processing and segmentation.
- **Model 2 — MRI:** general MRI volumetric processing and segmentation.
- **Model 3 — Focused detection:** one selected organ/disease-specific detection or classification model, potentially using CT or MRI.

The doctor-facing AI assistant is a separate platform capability; it is not counted as one of the three core imaging models.

---

## 2. Users and Roles

| Actor | Main responsibilities |
|---|---|
| Platform Superadmin | Operates the SaaS platform, manages organizations at platform level, and oversees platform-wide configuration and operational administration. |
| Organization Admin | Manages their hospital's organization membership and relevant organization-level settings and access. |
| Doctor | Reviews assigned studies, examines imaging and AI outputs, uses visualization and reports, and may use the context-aware assistant as a support tool. |
| Technician | Receives or processes assigned CT/MR studies, uploads imaging data, and monitors the technical preparation and processing workflow. |
| Patient | A patient record associated with a hospital and its studies. A patient does not need a MedSpatial login account in the current scope. |

Authorization must be enforced on the server, not only by hiding interface controls. Organization membership and role determine access to organization-owned records and actions.

---

## 3. Architectural Principles

1. **Multi-tenancy by organization:** organization-owned data must be isolated between hospitals.
2. **Clear separation of concerns:** Django project configuration, shared core utilities, business services, AI workflows, integrations, and presentation assets have distinct locations.
3. **Reusable shared conventions:** retain the project's established custom BLL/DLL patterns, custom mixins, forms, views, and utilities where they are suitable. Do not replace these conventions wholesale with generic Django mixins.
4. **Modality-specific processing:** CT and MRI have separate preprocessing and inference pipelines.
5. **Traceable clinical workflow:** studies, assignments, processing states, reports, and important user/system actions should be traceable.
6. **Medical-image geometry preservation:** preserve DICOM voxel spacing, orientation, origin, coordinate conventions, and transforms through preprocessing and mesh generation.
7. **Human oversight:** AI outputs are assistive and must be reviewed by qualified users.
8. **Measured performance:** report metrics only when their definitions, data sources, and evaluation conditions are known.
9. **Incremental delivery:** implement and validate one module at a time, avoiding unnecessary structural expansion.

---

## 4. Target System Architecture

### 4.1 High-level layers

**Presentation layer**  
Django templates and static assets provide the web interface. Interactive 3D visualization is planned for a later stage using a suitable JavaScript visualization library such as vtk.js or Three.js. The final library and UI design remain implementation decisions.

**Application and business-services layer**  
Django services manage organizations, users, professional profiles, patient records, studies, imaging ingestion, reports, audit events, and analytics.

**AI layer**  
A shared AI platform coordinates model configuration and execution. Separate CT, MRI, and focused disease-detection modules contain their own modality/task-specific processing. The AI assistant remains a separate capability.

**Data and file layer**  
Relational application data stores organizations, identities, patient records, studies, assignments, processing metadata, reports, and audit records. DICOM inputs and derived artifacts such as masks and meshes are stored through a controlled media/storage arrangement. The precise database engine, object-storage provider, retention policy, and deployment topology are deployment decisions to be finalized.

**Integration layer**  
External API boundaries and optional integrations are isolated from core business services. Existing integration folders are retained only where they serve a confirmed MedSpatial requirement.

### 4.2 Finalized project structure

```text
MEDSPACIAL-V1-SYSTEM/
├── manage.py
├── requirements.txt
├── root/
│   ├── settings/
│   ├── urls.py
│   ├── asgi.py
│   └── wsgi.py
├── src/
│   ├── core/
│   ├── services/
│   │   ├── organizations/
│   │   ├── users/
│   │   ├── doctors/
│   │   ├── patients/
│   │   ├── technicians/
│   │   ├── studies/
│   │   ├── imaging/
│   │   ├── reports/
│   │   ├── audit/
│   │   └── analytics/
│   ├── ai/
│   │   ├── ai_platform/
│   │   ├── imaging_ct/
│   │   ├── imaging_mri/
│   │   ├── disease_detection/
│   │   └── ai_assistant/
│   ├── external_api/
│   └── apps/
│       ├── stripe/
│       ├── whisper/
│       └── chatbot/
├── templates/
├── static/
├── media/
└── tests/
```

The structure is the agreed target baseline. The presence of a folder does not imply that its functionality is already implemented. The `src/apps/` integrations are optional and should be adapted, retained, or omitted according to confirmed requirements; they are not automatically part of the core product.

### 4.3 Module responsibilities

| Module | Responsibility |
|---|---|
| `root/` | Django project configuration, root URL routing, ASGI and WSGI entry points. |
| `src/core/` | Shared utilities, custom BLL/DLL conventions, custom mixins, common forms, filters, and reusable helpers. |
| `services/organizations/` | Hospital organizations, organization membership, and a minimal Department model. |
| `services/users/` | Account identity, authentication, common user profile fields, and role foundations. |
| `services/doctors/` | Doctor-specific professional profile and workflow information. |
| `services/technicians/` | Technician-specific profile and workflow information. |
| `services/patients/` | Hospital patient records; patient authentication is not required in the current scope. |
| `services/studies/` | Study records, organization ownership, patient association, assignment, status, and workflow. |
| `services/imaging/` | DICOM ingestion, validation, metadata extraction, and preparation of image volumes for AI/visualization. |
| `services/reports/` | Case reports, report status/lifecycle, and association with studies and reviewed outputs. |
| `services/audit/` | Traceable records of important user and system actions. |
| `services/analytics/` | Operational summaries and presentation of measured model/processing metrics. |
| `ai/ai_platform/` | Shared AI execution coordination, model registry/configuration, and common AI interfaces. |
| `ai/imaging_ct/` | CT-specific preprocessing, inference, segmentation, and output handling. |
| `ai/imaging_mri/` | MRI-specific preprocessing, inference, segmentation, and output handling. |
| `ai/disease_detection/` | One selected focused organ/disease detection or classification capability. |
| `ai/ai_assistant/` | Context-aware assistant for doctors, with bounded access to authorized case context and explicit safety limits. |
| `external_api/` | Boundaries for external APIs and integrations. |
| `apps/` | Optional integrations only when justified by confirmed requirements. |
| `templates/`, `static/` | Server-rendered interface templates and static assets. |
| `media/` | Uploaded DICOM data and derived files, subject to access control and storage policy. |
| `tests/` | Automated tests for services, permissions, tenant isolation, processing, and end-to-end workflows. |

### 4.4 Department model

MedSpatial uses one simple Department model within the Organizations service; it does not require a separate department application.

- A Department belongs to an Organization.
- A doctor may optionally be associated with a department where relevant.
- Technicians do not require a department association for the current workflow; they receive CT/MR study assignments.
- Keep the model minimal: name, optional code, description, and active status.
- Department head/contact and broader department-management features are not required unless a concrete workflow later demonstrates the need.

---

## 5. Core Data Concepts and Relationships

The following describes conceptual relationships; exact fields, constraints, and database implementation are to be finalized during module design.

- **Organization** represents a hospital/tenant.
- **User** represents an authenticated platform user and is associated with organizations through membership/role relationships as appropriate.
- **Doctor Profile** and **Technician Profile** extend the common user identity with role-specific information.
- **Department** belongs to one Organization and may be referenced by relevant professional profiles.
- **Patient Record** belongs to an Organization and may be associated with multiple Studies.
- **Study** belongs to an Organization, is associated with a Patient Record, and carries assignment and workflow status.
- **Imaging Series / Volume** belongs to a Study and represents validated imaging input and its technical metadata.
- **Processing Job** records a model/pipeline execution, its configuration/version, state, timing, and outputs.
- **Segmentation / Derived Artifact** records masks, meshes, and related metadata generated from a study.
- **Report** belongs to a Study and records clinician-authored or clinician-reviewed findings and relevant references to outputs.
- **Audit Event** records important actions with actor, organization, target, timestamp, and relevant event metadata.

Every organization-owned record must have an unambiguous tenant ownership path. Queries and object access must scope data to the active organization and the user's authorized membership.

---

## 6. Main End-to-End Workflows

### 6.1 Organization and user onboarding

1. Platform administration creates or activates a hospital Organization.
2. An Organization Admin is assigned or invited through the finalized onboarding process.
3. Organization membership and role are established.
4. Organization Admin manages authorized members.
5. Doctors and technicians access only the organization and studies permitted to them.

The exact invitation, approval, and account-verification policy remains **TBD**. Regardless of onboarding method, authorization and tenant isolation are mandatory.

### 6.2 Patient and study creation

1. An authorized hospital user creates or selects a Patient Record within the organization.
2. A Study is created and linked to that patient and organization.
3. A technician or other authorized user is assigned the study.
4. The study moves through defined workflow states (for example, created, awaiting upload, uploaded, processing, ready for review, completed, or failed).
5. State transitions are validated and recorded.

The final state names and transition rules will be defined during Studies module implementation.

### 6.3 DICOM ingestion and preparation

1. An authorized technician uploads DICOM files or a supported DICOM series.
2. The ingestion service validates file structure and required metadata.
3. The service groups files into the appropriate series/study context and checks consistency.
4. Metadata is extracted, including modality and image geometry.
5. The system prepares a volume for the appropriate modality-specific pipeline.
6. Invalid or incomplete inputs are rejected or flagged with actionable errors; original inputs are not silently overwritten.

The initial supported DICOM profiles, upload limits, and retention rules remain **TBD**.

### 6.4 CT processing workflow

1. A validated CT volume is routed to `ai/imaging_ct/`.
2. CT-specific preprocessing is applied using documented parameters.
3. A compatible pretrained segmentation model is executed through the shared AI platform.
4. The system stores segmentation masks, model/version details, processing status, and timing.
5. Masks are converted into surface/mesh representations where needed.
6. Geometry and coordinate transforms are preserved so that the mesh aligns with the source volume.
7. Authorized doctors review the volume, segmentation, and derived 3D visualization.
8. Outputs and review decisions may be referenced by a report.

### 6.5 MRI processing workflow

1. A validated MRI volume is routed to `ai/imaging_mri/`.
2. MRI-specific preprocessing is applied; it is not assumed to be interchangeable with CT preprocessing.
3. A compatible pretrained segmentation model is executed.
4. Masks, model/version details, processing status, and timing are stored.
5. Derived surfaces are generated where appropriate, preserving source geometry.
6. Authorized doctors review the outputs and record relevant conclusions in the report workflow.

MRI sequences and model coverage vary. The platform must validate whether a selected model supports the incoming sequence/body region rather than assuming universal MRI compatibility.

### 6.6 Focused disease/organ model workflow

1. The selected task, target organ/disease, modality, and dataset are formally defined.
2. A suitable pretrained model is selected and, if justified, fine-tuned using permitted data.
3. The pipeline is registered through the AI platform with its version and supported input conditions.
4. The model produces task-specific outputs for eligible studies.
5. Outputs are presented as model-generated evidence for clinician review, not as a definitive diagnosis.
6. Performance is evaluated against suitable reference labels and documented with limitations.

The target organ/disease, model architecture, dataset, label definitions, and clinical claims remain **TBD**. This capability must not be represented as finalized until those choices are validated.

### 6.7 3D visualization workflow

3D surface rendering is a processing/visualization step, not itself an AI model.

```text
DICOM volume
   → modality-specific preprocessing
   → segmentation inference
   → segmentation mask
   → surface extraction / mesh generation
   → geometry and coordinate validation
   → interactive 3D visualization
```

The visualization must remain spatially consistent with the original scan. Voxel spacing, orientation, origin, and coordinate transforms must be preserved or explicitly transformed and documented. The front-end visualization library (vtk.js, Three.js, or another suitable option) will be selected during the UI/visualization phase.

### 6.8 Reporting and audit workflow

1. A doctor reviews the study and relevant AI/visualization outputs.
2. The doctor creates or updates a report.
3. The report records relevant study context and references to the reviewed outputs.
4. Report status and authorship are retained.
5. Important actions such as uploads, assignments, processing events, report changes, and access-sensitive operations are recorded in the audit service.

The report template, approval/sign-off rules, and retention periods remain **TBD**.

### 6.9 Doctor-facing AI assistant

1. An authorized doctor opens the assistant from an eligible study/case context.
2. The assistant receives only the case information the doctor is authorized to access.
3. It can explain available MedSpatial outputs, summarize relevant technical information, and answer bounded questions using the available case context.
4. It communicates uncertainty, missing information, and limitations.
5. The doctor independently evaluates the response and remains responsible for clinical interpretation and decisions.

The assistant must not claim autonomous diagnostic authority, invent missing findings, or expose another organization's data. Its model/provider, retrieval design, evaluation criteria, and deployment arrangement remain **TBD**.

---

## 7. AI Model Strategy and Evaluation

### 7.1 Model strategy

The project will prioritize suitable pretrained/open-weight models that can be run locally or self-hosted. Fine-tuning may be considered where justified by task coverage and permitted datasets. MedSpatial is not intended to train foundation models from scratch.

CT and MRI require separate pipeline implementations and validation. A pretrained model's published class coverage or benchmark performance does not guarantee support for every organ, scan protocol, modality, or hospital dataset.

A candidate discussed for investigation is **VISTA / NV-Segment-CTMR** (MONAI ecosystem). It is a candidate only, not a finalized dependency or selected production model. Its supported modalities/classes, hardware requirements, model terms, and license must be checked against the intended use before adoption. TotalSegmentator is CT-centric and must not be assumed to provide general MRI coverage.

### 7.2 Evaluation metrics

Metrics should be selected according to the task and available ground truth.

| Area | Potential measures | Interpretation |
|---|---|---|
| Segmentation overlap | Dice Similarity Coefficient (DSC), Intersection over Union (IoU) | Agreement between predicted and reference masks. |
| Boundary accuracy | HD95, surface distance | Difference between predicted and reference boundaries. |
| Volumetric accuracy | Absolute/relative volume error | Difference in measured segmented volume. |
| Processing performance | Preprocessing time, inference time, mesh-generation time | Operational performance for a defined hardware/software configuration. |
| Focused detection/classification | Sensitivity, specificity, precision, recall, F1, AUROC as appropriate | Task-specific performance against validated labels. |
| Assistant quality | Factuality, groundedness, safety, usefulness, and clinician review | Separate evaluation from imaging model metrics. |

Per-case performance must not be fabricated. Ground-truth-based metrics can be reported only where suitable reference annotations exist. Published benchmark results must be clearly distinguished from MedSpatial's own measured results. Evaluation should use held-out data and document dataset composition, preprocessing, model version, hardware, and limitations.

### 7.3 Dataset and licensing considerations

Dataset selection must account for modality, target anatomy, annotation quality, permitted use, and license. For example, KiTS23 and LUNA16 have been discussed as possible research datasets for different kidney and lung-nodule tasks, but neither determines the final disease-model scope. Dataset labels must not be interpreted beyond what they actually annotate. Non-commercial or research-only terms may prevent deployment in a commercial SaaS product; license review is required before use.

---

## 8. Security, Privacy, and Tenant Isolation

The system handles sensitive medical information and must be designed with privacy and access control as core requirements.

- Authenticate all non-public application access.
- Enforce role-based permissions and organization membership on the server.
- Scope every organization-owned query and object lookup to the active authorized organization.
- Prevent cross-tenant access through direct object identifiers, search endpoints, file URLs, exports, and background jobs.
- Validate uploaded files and restrict accepted formats, sizes, and processing paths.
- Store DICOM and derived artifacts outside public static paths; serve them only through authorized access mechanisms.
- Protect secrets and production configuration; do not commit credentials.
- Use secure transport in deployed environments.
- Record security-relevant and clinically important actions in audit records.
- Apply appropriate backup, recovery, retention, and deletion policies.
- Avoid exposing patient-identifying data to external AI services. The intended AI approach is local/self-hosted where feasible; any external integration requires explicit privacy and security review.
- Ensure background AI jobs retain organization/study ownership context and cannot bypass tenant checks.

The precise regulatory regime, hosting region, encryption/key-management design, retention periods, and operational incident procedures must be confirmed before production deployment. This document does not claim regulatory certification or compliance.

---

## 9. Reliability and Error Handling

- Preserve original uploaded imaging data as immutable source input wherever feasible.
- Track processing jobs with explicit states, timestamps, model versions, and failure reasons.
- Make retries controlled and safe; avoid duplicate artifacts or inconsistent study states.
- Validate input modality and model compatibility before inference.
- Handle partial uploads, malformed DICOM series, unsupported sequences, resource exhaustion, and inference failures explicitly.
- Do not silently substitute one model or modality pipeline for another.
- Keep derived outputs traceable to the source study and exact processing configuration.
- Provide understandable error messages to users while keeping sensitive technical details in protected logs.

---

## 10. Testing and Quality Assurance

Testing will be performed incrementally as each module is implemented.

**Backend and domain tests**
- Model constraints and relationships.
- Organization membership and role permissions.
- Tenant isolation for list, detail, update, delete, search, download, and export operations.
- Study assignment and state-transition rules.
- DICOM validation and metadata extraction.
- Report lifecycle and audit event creation.

**AI and imaging tests**
- Supported modality/sequence validation.
- Preprocessing reproducibility.
- Model input/output shape and metadata checks.
- Segmentation geometry alignment with source volume.
- Mesh orientation, scale, and coordinate alignment.
- Evaluation against suitable annotated test data.
- Failure and retry behavior.

**Security and integration tests**
- Cross-organization access denial.
- Unauthorized file access denial.
- Background-job tenant context.
- Authentication and session behavior.
- API boundary validation.

**End-to-end acceptance**
- Organization onboarding.
- User role assignment.
- Patient and study creation.
- DICOM upload and validation.
- CT/MRI processing.
- Doctor review and visualization.
- Report creation and audit trail.
- Assistant access restrictions and safe-response behavior.

---

## 11. Development Roadmap

The agreed implementation sequence is:

1. Users.
2. Organizations (designed together with Users).
3. Doctors and Technicians.
4. Patients.
5. Studies.
6. Imaging/DICOM.
7. Reports and Audit.
8. AI Platform.
9. CT imaging workflow.
10. MRI imaging workflow.
11. Focused disease-detection model.
12. AI Assistant.
13. Analytics integration.
14. UI selection and visual design.
15. JavaScript and vtk.js/Three.js visualization.
16. End-to-end integration, testing, security review, and documentation.

For each module:
1. Inspect existing code only to understand coding conventions and reusable components.
2. Agree responsibilities, fields, relationships, constraints, and permissions.
3. Implement the module.
4. Check imports, migrations, permissions, and tenant isolation.
5. Run Django checks and relevant tests.
6. Proceed only after the module is stable.

The existing Django codebase is a reference for coding style and reusable architectural patterns (including custom BLL/DLL, mixins, forms, views, and utilities). Its older ERP, billing, pharmacy, telemedicine, or unrelated healthcare features do not define MedSpatial's product requirements.

---

## 12. Open Decisions (Explicitly TBD)

The following are intentionally not presented as finalized decisions:

- Focused disease/organ target, modality, model, dataset, and label definitions.
- Exact CT and MRI pretrained model selection and supported anatomical coverage.
- Final DICOM conformance profile, upload limits, and supported modalities/sequences.
- Database and file/object storage technology and deployment topology.
- Organization onboarding, invitations, and account-verification policy.
- Detailed study status transitions and assignment rules.
- Report template, sign-off process, and retention policy.
- Final 3D visualization library and interface design.
- AI assistant model, retrieval strategy, evaluation protocol, and deployment.
- Production hosting region, regulatory obligations, retention, backup, and incident response.
- Optional integration decisions for Stripe, Whisper, or chatbot-related packages.

These decisions should be made when the relevant module is designed, using feasibility, privacy, licensing, performance, and project scope as criteria.

---

## 13. Summary

MedSpatial's target architecture separates hospital-facing business services from imaging ingestion, AI processing, visualization preparation, reporting, and platform integrations. Its central design commitments are organization-level data isolation, separate CT and MRI pipelines, traceable study workflows, geometry-preserving 3D outputs, measured model performance, and clinician oversight of AI-generated information.

This document is the target-system architecture baseline. It describes what MedSpatial is intended to become, not an audit of what an earlier or reference codebase currently implements.

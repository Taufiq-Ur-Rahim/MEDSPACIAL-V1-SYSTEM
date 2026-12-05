# MedSpatial — Complete System Architecture, SRS & UML Diagram Reference

> **Project Title:** MedSpatial — AI-Assisted 2D-to-3D Medical Imaging and Spatial Anatomy Visualization Platform  
> **Document:** Complete Project Requirements, System Architecture and Diagram Specification  
> **Project Type:** BSCS Final Year Project — Software Engineering / Medical Imaging  
> **Project Status:** Backend foundation established; complete MVP under development  
> **Primary Technologies:** Django, Python, Jinja2, Bootstrap, JavaScript, Three.js, VTK  
> **Primary Imaging Modality:** CT  
> **Additional Imaging Modality:** MRI  
> **Secondary Imaging Input:** X-ray  
> **Document Purpose:** Reference for preparing the complete Software Requirements Specification (SRS), UML diagrams,
> database diagrams, and system architecture documentation.

---

# 1. Project Overview

## 1.1 Introduction

MedSpatial is an AI-assisted medical imaging and spatial anatomy visualization platform designed to transform
conventional medical imaging data into interactive three-dimensional anatomical visualizations.

The platform aims to provide a centralized environment in which authorized medical professionals can upload medical
imaging studies, process imaging data, visualize anatomical structures in 3D, explore AI-assisted segmentation results,
and review relevant medical imaging information.

Traditional medical imaging workflows primarily rely on two-dimensional image slices. Although these images contain
important diagnostic information, understanding the spatial relationships between anatomical structures often requires
professionals to mentally reconstruct three-dimensional anatomy from multiple slices.

MedSpatial addresses this limitation by providing a workflow that combines:

- Medical imaging data management.
- CT and MRI imaging support.
- DICOM imaging ingestion and validation.
- Medical image preprocessing.
- 2D image visualization.
- 3D volumetric reconstruction.
- Anatomical segmentation.
- Disease-specific AI-assisted analysis.
- AI-assisted medical imaging explanations.
- Interactive spatial anatomy visualization.
- Medical imaging study management.

The system is designed as a focused medical imaging SaaS platform. It is not intended to replace a complete hospital
information system, electronic health record platform, pharmacy management system, or hospital billing solution.

## 1.2 Project Vision

The primary vision of MedSpatial is to make complex medical imaging data easier to explore, understand, and interpret
through AI-assisted processing and interactive 3D visualization.

The platform will allow users to move from conventional 2D medical imaging data toward an interactive 3D representation
of anatomical structures.

## 1.3 Main Objectives

1. Provide a secure platform for medical imaging study management.
2. Support CT and MRI imaging workflows.
3. Support secondary X-ray image upload and visualization.
4. Process DICOM-based medical imaging studies.
5. Convert volumetric imaging data into interactive 3D representations.
6. Provide anatomical segmentation using AI-assisted models.
7. Support selected disease-specific AI analysis workflows.
8. Provide an AI assistant for explaining imaging results and anatomical information.
9. Allow users to interact with 3D anatomical structures.
10. Maintain processing history and relationships between imaging studies, results, and visualizations.
11. Provide an organized dashboard for doctors, organizations, and authorized users.
12. Establish an extensible architecture for integrating additional imaging models and visualization capabilities.

## 1.4 Project Scope

The complete MVP includes the following major areas:

| Area                    | Description                                                 | Planned MVP Status           |
|-------------------------|-------------------------------------------------------------|------------------------------|
| Authentication          | Secure login and user access                                | Foundation implemented       |
| Organizations           | Organization management and association                     | Foundation implemented       |
| Doctors                 | Doctor profiles and organization relationships              | Foundation implemented       |
| Patients                | Patient management and relationships                        | Foundation implemented       |
| Imaging studies         | Uploading and managing imaging studies                      | Complete workflow planned    |
| CT processing           | CT image ingestion, preprocessing and volumetric processing | Initial pipeline implemented |
| MRI processing          | MRI ingestion and volumetric processing                     | Planned                      |
| X-ray support           | 2D X-ray image upload and visualization                     | Planned                      |
| 3D visualization        | Interactive volumetric visualization                        | Planned expansion            |
| Anatomical segmentation | AI-assisted anatomical segmentation                         | Planned expansion            |
| Disease-specific AI     | Selected disease-specific analysis models                   | Planned                      |
| AI assistant            | Context-aware imaging and anatomy assistance                | Planned                      |
| Processing history      | Tracking imaging processing and outputs                     | Complete workflow planned    |
| Results management      | Managing and reviewing generated results                    | Complete workflow planned    |

**Important:** The table describes the overall MVP. It does not imply that every listed capability is already
implemented.

---

# 2. System Users and Actors

MedSpatial will support different user roles with permissions appropriate to their responsibilities.

## 2.1 Primary Actors

### 2.1.1 Platform Administrator

Responsible for platform-level administration.

Responsibilities:

- Manage platform users where authorized.
- Manage organizations.
- Monitor platform activity.
- Manage platform configuration.
- Review operational information.
- Maintain platform-level access policies.

### 2.1.2 Organization Owner / Administrator

Responsible for managing an organization's MedSpatial workspace.

Responsibilities:

- Manage organization information.
- Manage organization members.
- Manage doctor access.
- View organization imaging activity.
- Manage organizational settings.
- Access organization-level dashboards.

### 2.1.3 Doctor / Medical Professional

The primary functional user of the imaging platform.

Responsibilities:

- Access authorized patient records.
- Upload CT, MRI, and X-ray studies.
- Review imaging studies.
- Start available processing workflows.
- View 2D imaging slices.
- Explore 3D visualizations.
- Review segmentation results.
- Review available AI-assisted analysis.
- Interact with the AI assistant.
- View processing history and generated results.

### 2.1.4 Patient

A patient may have access to selected patient-facing functionality, depending on the final authorization policy.

Potential responsibilities:

- Access authorized personal imaging information.
- View shared imaging reports.
- View results explicitly shared by authorized medical professionals.

Patient access must be restricted and must not expose internal processing, administrative, or model-management
functionality.

### 2.1.5 AI Processing Services

Internal system actors responsible for processing imaging data.

Responsibilities:

- Validate imaging inputs.
- Preprocess imaging volumes.
- Execute supported AI models.
- Generate segmentation outputs.
- Generate disease-specific analysis outputs.
- Return processing metadata and results.

These are internal services, not ordinary human users.

### 2.1.6 AI Assistant Service

An internal service that receives permitted contextual information and user questions.

Responsibilities:

- Explain anatomical structures.
- Explain available processing results.
- Answer imaging-workflow questions.
- Provide educational medical imaging information.
- Summarize available non-diagnostic processing information.

The assistant must not present itself as a replacement for a qualified medical professional.

---

# 3. Overall System Architecture

## 3.1 Architectural Style

MedSpatial follows a Django-based modular web application architecture.

The application uses a server-rendered frontend with Django templates, Jinja-style templating where configured,
Bootstrap, and JavaScript.

The backend is responsible for authentication, authorization, business logic, data management, and orchestration of
imaging workflows.

AI processing and visualization capabilities are integrated into the existing platform architecture rather than
replacing the existing backend.

The frontend will be enhanced using the selected Zengnia-inspired UI assets and design language. The Zengnia project is
a frontend reference, not a backend replacement.

## 3.2 High-Level Architecture

```mermaid
flowchart TB
    U[Platform Users]

    subgraph FRONTEND["Presentation Layer"]
        UI[MedSpatial Web Interface]
        DASH[Dashboard and Management UI]
        IMG[Medical Imaging Workspace]
        VIEW2D[2D Image Viewer]
        VIEW3D[3D Visualization Interface]
        ASSIST[AI Assistant Interface]
    end

    subgraph BACKEND["Django Application Layer"]
        AUTH[Authentication and Authorization]
        ORG[Organization Module]
        DOC[Doctor Module]
        PAT[Patient Module]
        STUDY[Imaging Study Management]
        PROCESS[Imaging Processing Orchestration]
        RESULTS[Results Management]
        HISTORY[Processing History]
        AIAPI[AI Assistant Integration]
    end

    subgraph AI["Imaging and AI Processing Layer"]
        CT[CT Processing Pipeline]
        MRI[MRI Processing Pipeline]
        XRAY[X-ray Processing Pipeline]
        PRE[Image Preprocessing]
        SEG[Anatomical Segmentation]
        DISEASE[Disease-Specific AI]
        VOLUME[Volumetric Reconstruction]
        LLM[AI Assistance Service]
    end

    subgraph VIS["Visualization Layer"]
        THREE[Three.js]
        VTK[VTK / vtk.js]
        SLICE[2D Slice Rendering]
        MODEL[3D Model Rendering]
    end

    subgraph DATA["Data Layer"]
        DB[(Application Database)]
        FILES[(Medical Imaging Storage)]
        OUTPUT[(Generated Results Storage)]
        LOGS[(Processing Metadata and Logs)]
    end

    U --> UI
    UI --> DASH
    UI --> IMG
    UI --> ASSIST
    IMG --> VIEW2D
    IMG --> VIEW3D
    UI --> AUTH
    UI --> ORG
    UI --> DOC
    UI --> PAT
    UI --> STUDY
    STUDY --> PROCESS
    PROCESS --> CT
    PROCESS --> MRI
    PROCESS --> XRAY
    CT --> PRE
    MRI --> PRE
    XRAY --> PRE
    PRE --> SEG
    PRE --> DISEASE
    PRE --> VOLUME
    PROCESS --> RESULTS
    PROCESS --> HISTORY
    RESULTS --> DB
    HISTORY --> DB
    STUDY --> DB
    STUDY --> FILES
    SEG --> OUTPUT
    DISEASE --> OUTPUT
    VOLUME --> OUTPUT
    RESULTS --> VIEW2D
    RESULTS --> VIEW3D
    VIEW2D --> SLICE
    VIEW3D --> THREE
    VIEW3D --> VTK
    SLICE --> FILES
    MODEL --> OUTPUT
    THREE --> MODEL
    VTK --> MODEL
    AIAPI --> LLM
    ASSIST --> AIAPI
    LLM --> DB
    PROCESS --> LOGS
```

## 3.3 Presentation Layer

The presentation layer contains all user-facing interfaces.

Major interfaces:

- Login and authentication pages.
- Dashboard.
- Organization management.
- Doctor management.
- Patient management.
- Imaging study management.
- Imaging upload interface.
- CT workspace.
- MRI workspace.
- X-ray viewer.
- 2D image viewer.
- 3D anatomy viewer.
- Segmentation results interface.
- Disease-specific AI results interface.
- AI assistant interface.
- Processing history interface.
- User profile and settings.

The dashboard will use the Zengnia-inspired frontend design, but all page layouts and components must be adapted to the
MedSpatial workflows.

## 3.4 Backend Application Layer

The Django backend remains the main application and business-logic layer.

It is responsible for:

- Authentication.
- User permissions.
- Organization relationships.
- Doctor relationships.
- Patient relationships.
- Imaging study management.
- Processing requests.
- Processing status management.
- Results management.
- AI service integration.
- Processing history.
- Data access control.

The existing backend modules must be preserved unless a specific requirement justifies a change.

## 3.5 AI Processing Layer

The AI processing layer handles the actual medical imaging operations.

It includes:

1. CT processing.
2. MRI processing.
3. X-ray preprocessing and supported image analysis.
4. Image preprocessing.
5. Anatomical segmentation.
6. Disease-specific AI inference.
7. Volumetric reconstruction.
8. AI-assisted interpretation and explanation.

Processing services should be modular so that new models can be integrated without rewriting the entire Django
application.

## 3.6 Visualization Layer

The visualization layer is responsible for displaying medical imaging data.

### Three.js

Three.js can be used for:

- Interactive 3D scenes.
- Anatomical surface meshes.
- Rotation and zoom.
- Model selection.
- Object visibility.
- Color customization.
- Spatial interaction.
- Lighting and camera controls.

### VTK / vtk.js

VTK-based visualization can be used for:

- Medical volume rendering.
- CT and MRI volume visualization.
- Transfer functions.
- Volume opacity controls.
- Multi-planar reconstruction.
- Slice-based exploration.
- Advanced medical visualization operations.

### Relationship Between Three.js and VTK

These technologies are complementary.

VTK/vtk.js is appropriate for medical volume visualization and scientific visualization workflows.

Three.js is appropriate for interactive 3D scene management, mesh visualization, and general spatial interaction.

The final implementation may use both technologies where appropriate. The SRS should describe their responsibilities
without requiring every visualization operation to be implemented twice.

## 3.7 Data Layer

The data layer contains:

- Application database records.
- User and organization records.
- Patient records.
- Imaging study metadata.
- Imaging file references.
- Processing metadata.
- Segmentation result references.
- Disease-specific AI result references.
- Visualization output references.
- Processing history.
- AI assistant conversation metadata where permitted.

Large medical imaging files and generated model outputs should be managed through suitable file or object storage rather
than unnecessarily storing their binary contents directly inside ordinary relational database records.

---

# 4. Main Functional Modules

## 4.1 Authentication and Authorization

The authentication module controls access to the platform.

Functional responsibilities:

- User registration where enabled.
- User login.
- User logout.
- Password management.
- Session management.
- Role-based permissions.
- Organization-level access control.
- Protected views.
- Access restrictions for patient imaging information.

## 4.2 Organization Management

The organization module provides the organizational structure of the platform.

Functional responsibilities:

- Create and update organization information.
- Manage organization profiles.
- Associate authorized users with organizations.
- Manage organization membership.
- View organization-level information.
- Control access to organizational resources.

## 4.3 Doctor Management

The doctor module manages medical professionals associated with organizations.

Functional responsibilities:

- Doctor profile management.
- Professional information.
- Organization association.
- Doctor activation and deactivation.
- Access management.
- Doctor-related imaging activity.

## 4.4 Patient Management

The patient module manages patient information.

Functional responsibilities:

- Create patient profiles.
- Update patient information.
- Search patients.
- View patient details.
- Associate imaging studies with patients.
- Enforce patient data access permissions.

## 4.5 Imaging Study Management

This is one of the central modules of MedSpatial.

Functional responsibilities:

- Create an imaging study.
- Associate the study with a patient.
- Identify imaging modality.
- Upload imaging files.
- Validate supported file formats.
- Store study metadata.
- Track study status.
- View uploaded studies.
- View associated processing history.
- Access generated results.

Supported modalities:

- CT.
- MRI.
- X-ray.

## 4.6 CT Processing Pipeline

CT is the initial reference implementation for the imaging architecture.

The CT workflow includes:

1. Receive CT imaging input.
2. Validate uploaded files.
3. Identify the imaging series.
4. Read DICOM metadata.
5. Load image slices.
6. Reconstruct a volumetric representation.
7. Apply preprocessing where required.
8. Generate a volume suitable for visualization.
9. Execute available anatomical segmentation.
10. Save generated processing outputs.
11. Update processing status.
12. Make results available to the visualization interface.

The initial anatomical segmentation integration may use TotalSegmentator, subject to the supported model configuration
and hardware requirements.

## 4.7 MRI Processing Pipeline

MRI processing will extend the imaging architecture established by CT.

Functional responsibilities:

1. Receive MRI study input.
2. Validate supported MRI files.
3. Read relevant imaging metadata.
4. Load MRI series.
5. Apply MRI-specific preprocessing.
6. Normalize image data where required.
7. Generate a volumetric representation.
8. Execute supported MRI segmentation models when integrated.
9. Save processing outputs.
10. Make the results available for visualization.

MRI preprocessing must be modality-aware. CT preprocessing assumptions, such as Hounsfield-unit windowing, must not be
applied blindly to MRI.

The specific MRI segmentation model is a future implementation decision and should be selected after evaluating suitable
models and datasets.

## 4.8 X-ray Processing

X-ray support is a secondary imaging capability.

Functional responsibilities:

- Upload X-ray images.
- Validate supported image formats.
- Store image metadata.
- Display original 2D images.
- Provide zoom and pan.
- Support available image enhancement operations.
- Integrate selected disease-specific analysis where implemented.

X-ray input is primarily two-dimensional and should not be treated as equivalent to a volumetric CT or MRI study.

A 3D reconstruction from a single conventional X-ray is not a guaranteed MVP capability.

## 4.9 Anatomical Segmentation

The segmentation module identifies anatomical structures from supported medical imaging data.

Functional responsibilities:

- Receive supported image volumes.
- Execute the selected segmentation model.
- Generate anatomical masks.
- Preserve spatial metadata.
- Store segmentation outputs.
- Associate outputs with their source imaging study.
- Allow users to inspect available structures.
- Make segmentation outputs available for visualization.

The CT implementation establishes the initial architecture.

MRI segmentation will require compatible MRI-specific models and preprocessing.

## 4.10 Disease-Specific AI Analysis

This module will provide selected AI-assisted analysis capabilities.

Functional responsibilities:

- Select a supported disease-specific analysis.
- Validate compatible imaging input.
- Prepare model input.
- Execute the selected inference model.
- Generate model output.
- Store inference metadata.
- Associate results with the source study.
- Present results to authorized users.

The final disease-specific models and supported conditions must be explicitly listed in the final SRS after the team
confirms the available models, datasets, and implementation feasibility.

The system must distinguish between:

- Anatomical segmentation.
- Disease-specific detection or classification.
- AI-generated explanations.

These are different operations and must not be represented as one generic AI function.

AI outputs are assistance tools and are not independent clinical diagnoses.

## 4.11 AI Assistant

The AI assistant will provide contextual support for medical imaging exploration.

Functional responsibilities:

- Accept user questions.
- Provide anatomy-related explanations.
- Explain imaging terminology.
- Explain available segmentation results.
- Summarize processing metadata.
- Provide educational information.
- Answer questions about supported imaging workflows.
- Maintain permitted conversation context.
- Enforce user access restrictions.

The assistant must only access information that the current user is authorized to view.

It must not invent imaging findings or claim that an AI-generated explanation is a confirmed medical diagnosis.

## 4.12 2D Imaging Viewer

Functional responsibilities:

- Display original imaging slices.
- Navigate between slices.
- Zoom.
- Pan.
- Adjust supported display settings.
- Display relevant imaging metadata.
- Support multi-planar views where available.

## 4.13 3D Visualization Workspace

Functional responsibilities:

- Display reconstructed volumes.
- Display available anatomical structures.
- Rotate the 3D scene.
- Zoom and pan.
- Change camera orientation.
- Show and hide structures.
- Adjust opacity.
- Select anatomical structures.
- Change display colors where supported.
- Switch between supported visualization modes.
- Display associated imaging metadata.

The 3D workspace should provide a connection between the source 2D images and the resulting 3D representation.

## 4.14 Processing History and Results Management

Functional responsibilities:

- Store processing records.
- Associate processing records with imaging studies.
- Track processing status.
- Record selected processing operation.
- Store processing timestamps.
- Store model and version information where available.
- Reference generated output files.
- Display previous results.
- Allow authorized users to review processing history.

---

# 5. Complete MVP Workflow

## 5.1 General Imaging Workflow

```mermaid
flowchart TD
    START([Start])
    LOGIN[User Login]
    AUTH{Authenticated and Authorized?}
    DASH[Open Dashboard]
    PAT[Select or Create Patient]
    STUDY[Create Imaging Study]
    MODALITY{Select Modality}
    UPLOAD[Upload Imaging Data]
    VALIDATE[Validate Files and Metadata]
    VALID{Input Valid?}
    ERROR[Display Validation Error]
    PROCESS[Create Processing Job]
    RESULT[Execute Modality-Specific Pipeline]
    SAVE[Save Processing Outputs]
    STATUS[Update Processing Status]
    VIEW[Open Imaging Workspace]
    EXPLORE[Explore 2D and 3D Results]
    AI{Optional AI Analysis?}
    ANALYZE[Execute Supported AI Analysis]
    ASSIST{Use AI Assistant?}
    CHAT[Ask Contextual Question]
    HISTORY[View Processing History]
    END([End])
    START --> LOGIN
    LOGIN --> AUTH
    AUTH -->|No| LOGIN
    AUTH -->|Yes| DASH
    DASH --> PAT
    PAT --> STUDY
    STUDY --> MODALITY
    MODALITY --> UPLOAD
    UPLOAD --> VALIDATE
    VALIDATE --> VALID
    VALID -->|No| ERROR
    ERROR --> UPLOAD
    VALID -->|Yes| PROCESS
    PROCESS --> RESULT
    RESULT --> SAVE
    SAVE --> STATUS
    STATUS --> VIEW
    VIEW --> EXPLORE
    EXPLORE --> AI
    AI -->|Yes| ANALYZE
    AI -->|No| ASSIST
    ANALYZE --> ASSIST
    ASSIST -->|Yes| CHAT
    ASSIST -->|No| HISTORY
    CHAT --> HISTORY
    HISTORY --> END
```

## 5.2 CT Workflow

```mermaid
flowchart TD
    A[Upload CT Study]
    B[Validate DICOM Input]
    C[Read DICOM Metadata]
    D[Identify CT Series]
    E[Load Image Slices]
    F[Reconstruct 3D Volume]
    G[Apply CT Preprocessing]
    H[Prepare Volume for Visualization]
    I{Segmentation Requested?}
    J[Execute Anatomical Segmentation]
    K[Save Segmentation Masks]
    L[Save Volume and Metadata]
    M[Update Processing Record]
    N[Open CT Workspace]
    O[Display 2D Slices]
    P[Display 3D Volume]
    Q[Display Segmented Anatomy]
    R[Processing Complete]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I -->|Yes| J
    J --> K
    K --> L
    I -->|No| L
    L --> M
    M --> N
    N --> O
    N --> P
    K --> Q
    P --> R
    O --> R
    Q --> R
```

## 5.3 MRI Workflow

```mermaid
flowchart TD
    A[Upload MRI Study]
    B[Validate MRI Input]
    C[Read MRI Metadata]
    D[Identify MRI Series]
    E[Load MRI Images]
    F[Apply MRI-Specific Preprocessing]
    G[Normalize or Prepare Image Data]
    H[Reconstruct MRI Volume]
    I{Supported MRI Model Available?}
    J[Execute MRI Segmentation]
    K[Save Segmentation Output]
    L[Save MRI Volume]
    M[Save Processing Metadata]
    N[Open MRI Workspace]
    O[Display MRI Slices]
    P[Display MRI Volume]
    Q[Display Segmentation]
    R[Complete]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I -->|Yes| J
    J --> K
    K --> L
    I -->|No| L
    L --> M
    M --> N
    N --> O
    N --> P
    K --> Q
    O --> R
    P --> R
    Q --> R
```

## 5.4 Disease-Specific AI Workflow

```mermaid
flowchart TD
    A[Select Imaging Study]
    B[Select Supported AI Analysis]
    C[Check User Permission]
    D[Check Modality Compatibility]
    E{Compatible?}
    F[Display Compatibility Error]
    G[Prepare Model Input]
    H[Load Selected Model]
    I[Execute Inference]
    J[Validate Model Output]
    K[Save Inference Results]
    L[Save Model Metadata]
    M[Associate Results with Study]
    N[Display AI-Assisted Results]
    O[Medical Professional Review]
    A --> B
    B --> C
    C --> D
    D --> E
    E -->|No| F
    E -->|Yes| G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
```

## 5.5 AI Assistant Workflow

```mermaid
flowchart TD
    A[Open AI Assistant]
    B[Enter Question]
    C[Authenticate User]
    D[Identify Requested Context]
    E[Check Access Permissions]
    F{Context Authorized?}
    G[Reject Restricted Context]
    H[Retrieve Permitted Study Information]
    I[Prepare Context]
    J[Send Request to AI Service]
    K[Generate Response]
    L[Validate and Format Response]
    M[Display Response]
    N[Store Permitted Conversation Metadata]
    O[End]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -->|No| G
    F -->|Yes| H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> N
    N --> O
    G --> O
```

---

# 6. Database and ERD Specification

## 6.1 ERD Purpose

The Entity Relationship Diagram describes the logical relationships between the major entities in MedSpatial.

The final ERD must be reconciled with the actual Django models and migrations before being included as the definitive
physical database design.

The following diagram is a conceptual target ERD for the complete MVP. It is not a claim that every entity or field
already exists in the current database.

## 6.2 Main Entities

### User

Represents an authenticated platform user.

Potential attributes:

- id
- username
- email
- password
- role
- is_active
- created_at
- updated_at

### Organization

Represents an organization using MedSpatial.

Potential attributes:

- id
- name
- description
- contact_email
- address
- owner_id
- is_active
- created_at
- updated_at

### OrganizationMember

Represents a user's membership in an organization.

Potential attributes:

- id
- organization_id
- user_id
- role
- is_active
- joined_at

### Doctor

Represents a medical professional.

Potential attributes:

- id
- user_id
- organization_id
- qualification
- specialization
- designation
- is_active

### Patient

Represents a patient.

Potential attributes:

- id
- organization_id
- patient_identifier
- first_name
- last_name
- date_of_birth
- gender
- contact_information
- created_at
- updated_at

### ImagingStudy

Represents a medical imaging study.

Potential attributes:

- id
- patient_id
- organization_id
- uploaded_by_id
- modality
- study_description
- study_date
- study_instance_uid
- status
- created_at

### ImagingSeries

Represents a series belonging to an imaging study.

Potential attributes:

- id
- study_id
- series_instance_uid
- series_description
- modality
- image_count
- metadata
- created_at

### ImagingFile

Represents an uploaded imaging file or stored file reference.

Potential attributes:

- id
- study_id
- series_id
- file_path
- original_filename
- file_format
- file_size
- checksum
- metadata
- uploaded_at

### ProcessingJob

Represents an imaging processing operation.

Potential attributes:

- id
- study_id
- requested_by_id
- processing_type
- pipeline_name
- status
- started_at
- completed_at
- error_message
- created_at

### ProcessingOutput

Represents a generated processing output.

Potential attributes:

- id
- processing_job_id
- output_type
- file_path
- metadata
- created_at

### ModelRegistry

Represents an available AI model and its configuration.

Potential attributes:

- id
- model_name
- model_type
- modality
- version
- model_path
- configuration
- is_active
- created_at

### InferenceResult

Represents an AI inference result.

Potential attributes:

- id
- processing_job_id
- model_id
- result_type
- result_data
- output_path
- created_at

### SegmentationResult

Represents an anatomical segmentation result.

Potential attributes:

- id
- processing_job_id
- model_id
- segmentation_type
- mask_path
- structure_metadata
- created_at

### AIConversation

Represents an AI assistant conversation.

Potential attributes:

- id
- user_id
- study_id
- title
- created_at
- updated_at

### AIMessage

Represents a message in an AI assistant conversation.

Potential attributes:

- id
- conversation_id
- role
- content
- created_at

### AuditLog

Represents a relevant system activity record.

Potential attributes:

- id
- user_id
- action
- entity_type
- entity_id
- timestamp
- metadata

## 6.3 Conceptual ERD

```mermaid
erDiagram
    USER ||--o| DOCTOR: has_profile
    USER ||--o{ ORGANIZATION_MEMBER: joins
    ORGANIZATION ||--o{ ORGANIZATION_MEMBER: contains
    ORGANIZATION ||--o{ DOCTOR: employs
    ORGANIZATION ||--o{ PATIENT: manages
    USER ||--o{ IMAGING_STUDY: uploads
    PATIENT ||--o{ IMAGING_STUDY: owns
    ORGANIZATION ||--o{ IMAGING_STUDY: manages
    IMAGING_STUDY ||--o{ IMAGING_SERIES: contains
    IMAGING_SERIES ||--o{ IMAGING_FILE: contains
    IMAGING_STUDY ||--o{ IMAGING_FILE: contains
    IMAGING_STUDY ||--o{ PROCESSING_JOB: processed_by
    USER ||--o{ PROCESSING_JOB: requests
    PROCESSING_JOB ||--o{ PROCESSING_OUTPUT: generates
    PROCESSING_JOB ||--o{ INFERENCE_RESULT: produces
    PROCESSING_JOB ||--o{ SEGMENTATION_RESULT: produces
    MODEL_REGISTRY ||--o{ INFERENCE_RESULT: used_by
    MODEL_REGISTRY ||--o{ SEGMENTATION_RESULT: used_by
    USER ||--o{ AI_CONVERSATION: creates
    IMAGING_STUDY o|--o{ AI_CONVERSATION: contextualizes
    AI_CONVERSATION ||--o{ AI_MESSAGE: contains
    USER ||--o{ AUDIT_LOG: performs
```

## 6.4 ERD Design Notes

1. One organization may have multiple authorized members.
2. A doctor may be associated with an organization.
3. A patient may have multiple imaging studies.
4. An imaging study may contain multiple series.
5. A series may contain multiple imaging files.
6. An imaging study may have multiple processing jobs.
7. A processing job may generate multiple outputs.
8. An imaging job may use one or more AI models, depending on the workflow.
9. Segmentation results must reference their source processing job.
10. Inference results must reference the model used.
11. An AI conversation may optionally be associated with an imaging study.
12. Every generated result must be traceable to its originating study and processing operation.

The final implementation must use the actual existing model relationships, field names, and ownership rules.

---

# 7. UML Class Diagram

## 7.1 Purpose

The class diagram represents the major conceptual classes and their relationships.

It describes the target system structure, including application entities, imaging processing services, and
visualization-related services.

The final class diagram should be split into smaller diagrams if the complete diagram becomes difficult to read.

## 7.2 Main Class Diagram

```mermaid
classDiagram
    class User {
        +id
        +username
        +email
        +role
        +is_active
        +authenticate()
        +logout()
    }

    class Organization {
        +id
        +name
        +description
        +is_active
        +create()
        +update()
    }

    class OrganizationMember {
        +id
        +role
        +is_active
        +join_organization()
    }

    class Doctor {
        +id
        +qualification
        +specialization
        +designation
        +update_profile()
    }

    class Patient {
        +id
        +patient_identifier
        +first_name
        +last_name
        +date_of_birth
        +create_patient()
        +update_patient()
    }

    class ImagingStudy {
        +id
        +modality
        +study_date
        +status
        +upload_study()
        +get_metadata()
        +get_series()
    }

    class ImagingSeries {
        +id
        +series_uid
        +description
        +image_count
        +get_files()
    }

    class ImagingFile {
        +id
        +file_path
        +file_format
        +file_size
        +validate()
        +get_metadata()
    }

    class ProcessingJob {
        +id
        +processing_type
        +status
        +started_at
        +completed_at
        +start()
        +cancel()
        +update_status()
    }

    class ProcessingOutput {
        +id
        +output_type
        +file_path
        +metadata
        +get_output()
    }

    class ModelRegistry {
        +id
        +model_name
        +version
        +modality
        +load_model()
        +get_configuration()
    }

    class InferenceResult {
        +id
        +result_type
        +result_data
        +get_result()
    }

    class SegmentationResult {
        +id
        +mask_path
        +structure_metadata
        +get_masks()
    }

    class ImagingPipeline {
        +validate_input()
        +preprocess()
        +execute()
        +save_output()
    }

    class CTPipeline {
        +load_dicom()
        +reconstruct_volume()
        +preprocess_ct()
        +execute_segmentation()
    }

    class MRIPipeline {
        +load_mri()
        +preprocess_mri()
        +reconstruct_volume()
    }

    class XRayPipeline {
        +load_image()
        +preprocess_image()
    }

    class VisualizationService {
        +prepare_volume()
        +prepare_mesh()
        +get_visualization_data()
    }

    class AIService {
        +load_model()
        +run_inference()
        +validate_output()
    }

    class AIAssistant {
        +create_conversation()
        +process_question()
        +generate_response()
    }

    class AIConversation {
        +id
        +title
        +created_at
        +get_messages()
    }

    class AIMessage {
        +id
        +role
        +content
        +created_at
    }

    User "1" --> "0..*" OrganizationMember
    Organization "1" --> "0..*" OrganizationMember
    User "1" --> "0..1" Doctor
    Organization "1" --> "0..*" Doctor
    Organization "1" --> "0..*" Patient
    Patient "1" --> "0..*" ImagingStudy
    User "1" --> "0..*" ImagingStudy
    ImagingStudy "1" --> "1..*" ImagingSeries
    ImagingSeries "1" --> "0..*" ImagingFile
    ImagingStudy "1" --> "0..*" ProcessingJob
    ProcessingJob "1" --> "0..*" ProcessingOutput
    ProcessingJob "1" --> "0..*" InferenceResult
    ProcessingJob "1" --> "0..*" SegmentationResult
    ModelRegistry "1" --> "0..*" InferenceResult
    ModelRegistry "1" --> "0..*" SegmentationResult
    ImagingPipeline <|-- CTPipeline
    ImagingPipeline <|-- MRIPipeline
    ImagingPipeline <|-- XRayPipeline
    ImagingPipeline --> ProcessingJob
    ImagingPipeline --> VisualizationService
    AIService --> ModelRegistry
    AIService --> InferenceResult
    User "1" --> "0..*" AIConversation
    AIConversation "1" --> "1..*" AIMessage
    AIAssistant --> AIConversation
```

## 7.3 Class Diagram Implementation Notes

- The class diagram is conceptual and should not be treated as a direct replacement for actual Django models.
- Existing model classes should retain their actual names and relationships.
- Pipeline classes represent processing responsibilities and do not necessarily need to be Django models.
- Model registry functionality may be implemented using database records, configuration files, or a combination of both.
- Visualization services are responsible for preparing data for frontend rendering.
- Three.js and vtk.js are frontend visualization technologies and should not be represented as ordinary Django database
  models.

---

# 8. Use Case Diagram

## 8.1 Use Case Actors

- Platform Administrator
- Organization Administrator
- Doctor
- Patient
- AI Processing Service
- AI Assistant Service

## 8.2 Main Use Cases

### Platform Administrator

- Login.
- Manage platform users.
- Manage organizations.
- Monitor platform activity.
- Manage configuration.

### Organization Administrator

- Login.
- Manage organization profile.
- Manage members.
- Manage doctors.
- View organization dashboard.
- View organization imaging activity.

### Doctor

- Login.
- Manage profile.
- View patients.
- Create patient.
- Upload imaging study.
- View imaging studies.
- Process CT.
- Process MRI.
- Upload X-ray.
- View 2D images.
- View 3D visualization.
- Execute anatomical segmentation.
- Execute supported disease-specific AI analysis.
- View processing results.
- View processing history.
- Use AI assistant.

### Patient

- Login where patient access is enabled.
- View authorized personal imaging information.
- View shared results.

## 8.3 Complete Use Case Diagram

```mermaid
flowchart LR
    ADMIN[Platform Administrator]
    ORG[Organization Administrator]
    DOC[Doctor]
    PAT[Patient]
    AI[AI Processing Service]
    ASSIST[AI Assistant Service]

    subgraph SYSTEM["MedSpatial Platform"]
        UC1((Login))
        UC2((Manage Users))
        UC3((Manage Organizations))
        UC4((Manage Members))
        UC5((Manage Doctor Profiles))
        UC6((Manage Patients))
        UC7((Upload Imaging Study))
        UC8((Validate Imaging Input))
        UC9((Process CT))
        UC10((Process MRI))
        UC11((Upload X-ray))
        UC12((View 2D Images))
        UC13((View 3D Volume))
        UC14((Anatomical Segmentation))
        UC15((Disease-Specific AI Analysis))
        UC16((View Processing Results))
        UC17((View Processing History))
        UC18((Use AI Assistant))
        UC19((View Shared Results))
        UC20((Monitor Platform Activity))
    end

    ADMIN --> UC1
    ADMIN --> UC2
    ADMIN --> UC3
    ADMIN --> UC20
    ORG --> UC1
    ORG --> UC3
    ORG --> UC4
    ORG --> UC5
    ORG --> UC6
    ORG --> UC17
    DOC --> UC1
    DOC --> UC5
    DOC --> UC6
    DOC --> UC7
    DOC --> UC9
    DOC --> UC10
    DOC --> UC11
    DOC --> UC12
    DOC --> UC13
    DOC --> UC14
    DOC --> UC15
    DOC --> UC16
    DOC --> UC17
    DOC --> UC18
    PAT --> UC1
    PAT --> UC19
    UC7 --> UC8
    UC8 --> UC9
    UC8 --> UC10
    UC8 --> UC11
    UC9 --> UC14
    UC10 --> UC14
    UC14 --> UC13
    UC9 --> UC16
    UC10 --> UC16
    UC11 --> UC16
    UC15 --> UC16
    AI --> UC9
    AI --> UC10
    AI --> UC14
    AI --> UC15
    ASSIST --> UC18
```

## 8.4 Use Case Descriptions

### UC-01: User Login

**Primary Actor:** All authorized users.

**Precondition:** User has an active account.

**Main Flow:**

1. User opens the login page.
2. User enters credentials.
3. System validates the credentials.
4. System verifies account status and permissions.
5. System creates an authenticated session.
6. System redirects the user to the appropriate dashboard.

**Alternative Flow:**

- Invalid credentials: display an authentication error.
- Inactive account: deny access.
- Unauthorized account: display an appropriate access message.

**Postcondition:** User is authenticated or access is rejected.

### UC-02: Upload Imaging Study

**Primary Actor:** Doctor.

**Precondition:**

- Doctor is authenticated.
- Doctor has access to the selected patient.
- Supported imaging input is available.

**Main Flow:**

1. Doctor selects a patient.
2. Doctor opens imaging study management.
3. Doctor selects the imaging modality.
4. Doctor selects the imaging files.
5. System validates the uploaded input.
6. System reads available metadata.
7. System stores the imaging files and study metadata.
8. System creates the imaging study record.
9. System displays the study details.

**Alternative Flow:**

- Unsupported file: reject upload.
- Invalid input: display validation error.
- Missing required metadata: request additional information or apply the defined fallback policy.
- Storage failure: report the failure and prevent a false successful upload status.

**Postcondition:** A valid imaging study is stored and associated with the selected patient.

### UC-03: Process CT Study

**Primary Actor:** Doctor.

**Supporting Actor:** CT Processing Service.

**Precondition:** A valid CT study exists.

**Main Flow:**

1. Doctor opens the CT study.
2. Doctor requests processing.
3. System validates study compatibility.
4. System creates a processing job.
5. CT pipeline loads imaging data.
6. Pipeline reconstructs the volume.
7. Pipeline applies required preprocessing.
8. Available segmentation is executed when requested.
9. Outputs and metadata are saved.
10. Processing status is updated.
11. Doctor can open the generated results.

**Alternative Flow:**

- Invalid DICOM series: processing is rejected.
- Processing failure: error status is stored.
- Segmentation failure: the system records the failure without falsely reporting successful segmentation.
- Storage failure: the system records an unsuccessful processing outcome.

**Postcondition:** Processing results are available or the failure is recorded.

### UC-04: Process MRI Study

**Primary Actor:** Doctor.

**Supporting Actor:** MRI Processing Service.

**Precondition:** A valid MRI study exists.

**Main Flow:**

1. Doctor selects an MRI study.
2. Doctor requests processing.
3. System validates the MRI input.
4. MRI pipeline loads the series.
5. MRI-specific preprocessing is performed.
6. A volume is prepared.
7. Compatible segmentation is executed if available and requested.
8. Outputs are saved.
9. Processing history is updated.
10. Results become available for visualization.

**Postcondition:** MRI processing results are available or the failure is recorded.

### UC-05: View 3D Visualization

**Primary Actor:** Doctor.

**Precondition:** A compatible imaging volume or generated output exists.

**Main Flow:**

1. Doctor opens an imaging study.
2. Doctor selects the 3D workspace.
3. System retrieves authorized visualization data.
4. The frontend initializes the selected visualization engine.
5. The volume or model is rendered.
6. Doctor interacts with the 3D representation.
7. Doctor can rotate, zoom, and inspect available structures.

**Postcondition:** The imaging volume or anatomical model is displayed interactively.

### UC-06: Execute Disease-Specific AI Analysis

**Primary Actor:** Doctor.

**Supporting Actor:** AI Processing Service.

**Precondition:**

- A supported imaging study exists.
- A compatible model is available.
- User is authorized.

**Main Flow:**

1. Doctor selects a supported analysis.
2. System checks modality compatibility.
3. System prepares the model input.
4. AI service loads the selected model.
5. Model inference is executed.
6. Output is validated.
7. Results and model metadata are saved.
8. Results are associated with the source study.
9. Doctor reviews the AI-assisted output.

**Postcondition:** AI-assisted results are stored and available for authorized review.

### UC-07: Use AI Assistant

**Primary Actor:** Doctor.

**Supporting Actor:** AI Assistant Service.

**Precondition:** Doctor is authenticated.

**Main Flow:**

1. Doctor opens the assistant.
2. Doctor enters a question.
3. System validates the user's access to any requested study context.
4. System prepares permitted contextual information.
5. Assistant service generates a response.
6. System displays the response.
7. Permitted conversation metadata is stored.

**Postcondition:** A response is returned or an appropriate restriction is displayed.

---

# 9. Sequence Diagrams

Sequence diagrams show how the frontend, Django backend, database, processing services, and visualization components
communicate.

## 9.1 Authentication Sequence

```mermaid
sequenceDiagram
    actor User
    participant UI as Web Interface
    participant Auth as Django Authentication
    participant DB as Database
    User ->> UI: Open Login
    UI -->> User: Display Login Form
    User ->> UI: Submit Credentials
    UI ->> Auth: Authenticate Request
    Auth ->> DB: Retrieve User
    DB -->> Auth: User Information
    Auth ->> Auth: Validate Credentials and Status

    alt Valid Credentials
        Auth ->> DB: Retrieve Permissions
        DB -->> Auth: Permission Data
        Auth -->> UI: Create Authenticated Session
        UI -->> User: Redirect to Dashboard
    else Invalid Credentials
        Auth -->> UI: Authentication Error
        UI -->> User: Display Error
    end
```

## 9.2 Imaging Study Upload Sequence

```mermaid
sequenceDiagram
    actor Doctor
    participant UI as MedSpatial Frontend
    participant Django as Django Backend
    participant Auth as Authorization
    participant DB as Database
    participant Storage as Imaging Storage
    Doctor ->> UI: Select Patient and Upload Study
    UI ->> Django: Submit Study and Files
    Django ->> Auth: Verify User and Patient Access
    Auth -->> Django: Authorization Result

    alt Authorized
        Django ->> Django: Validate Modality and File Format
        Django ->> Storage: Store Imaging Files
        Storage -->> Django: File References
        Django ->> DB: Save Study Metadata
        DB -->> Django: Study Record
        Django -->> UI: Upload Successful
        UI -->> Doctor: Display Study Details
    else Unauthorized or Invalid
        Django -->> UI: Return Error
        UI -->> Doctor: Display Error
    end
```

## 9.3 CT Processing Sequence

```mermaid
sequenceDiagram
    actor Doctor
    participant UI as CT Workspace
    participant Django as Django Backend
    participant DB as Database
    participant Storage as Imaging Storage
    participant Pipeline as CT Pipeline
    participant Seg as Segmentation Service
    participant Output as Output Storage
    Doctor ->> UI: Request CT Processing
    UI ->> Django: Submit Processing Request
    Django ->> DB: Validate Study and Create Job
    DB -->> Django: Processing Job ID
    Django ->> Storage: Retrieve CT Input
    Storage -->> Django: Input File References
    Django ->> Pipeline: Start CT Processing
    Pipeline ->> Pipeline: Read DICOM Data
    Pipeline ->> Pipeline: Reconstruct Volume
    Pipeline ->> Pipeline: Apply CT Preprocessing

    opt Segmentation Requested
        Pipeline ->> Seg: Execute Segmentation
        Seg -->> Pipeline: Segmentation Masks
    end

    Pipeline ->> Output: Save Generated Outputs
    Output -->> Pipeline: Output References
    Pipeline -->> Django: Processing Result
    Django ->> DB: Save Outputs and Update Status
    DB -->> Django: Updated Records
    Django -->> UI: Processing Complete
    UI -->> Doctor: Display Results
```

## 9.4 MRI Processing Sequence

```mermaid
sequenceDiagram
    actor Doctor
    participant UI as MRI Workspace
    participant Django as Django Backend
    participant DB as Database
    participant Storage as Imaging Storage
    participant MRI as MRI Pipeline
    participant Model as MRI Model Service
    participant Output as Output Storage
    Doctor ->> UI: Request MRI Processing
    UI ->> Django: Submit Processing Request
    Django ->> DB: Validate Study and Create Job
    DB -->> Django: Job ID
    Django ->> Storage: Retrieve MRI Files
    Storage -->> Django: MRI Input
    Django ->> MRI: Start MRI Pipeline
    MRI ->> MRI: Load MRI Series
    MRI ->> MRI: Apply MRI Preprocessing
    MRI ->> MRI: Reconstruct Volume

    opt Compatible Segmentation Available
        MRI ->> Model: Request Segmentation
        Model -->> MRI: Segmentation Output
    end

    MRI ->> Output: Save Results
    Output -->> MRI: Output References
    MRI -->> Django: Processing Status and Results
    Django ->> DB: Save Processing Metadata
    Django -->> UI: Return Results
    UI -->> Doctor: Display MRI Workspace
```

## 9.5 Disease-Specific AI Sequence

```mermaid
sequenceDiagram
    actor Doctor
    participant UI as Results Interface
    participant Django as Django Backend
    participant DB as Database
    participant Registry as Model Registry
    participant AI as Inference Service
    participant Storage as Output Storage
    Doctor ->> UI: Select AI Analysis
    UI ->> Django: Submit Analysis Request
    Django ->> DB: Verify Study and Permissions
    DB -->> Django: Study Information
    Django ->> Registry: Find Compatible Model
    Registry -->> Django: Model Configuration

    alt Compatible Model Found
        Django ->> AI: Submit Inference Request
        AI ->> AI: Prepare Model Input
        AI ->> AI: Execute Inference
        AI ->> AI: Validate Output
        AI ->> Storage: Save Generated Result
        Storage -->> AI: Result Reference
        AI -->> Django: Inference Result
        Django ->> DB: Store Result and Model Metadata
        Django -->> UI: Return AI Result
        UI -->> Doctor: Display AI-Assisted Result
    else Model Unavailable
        Django -->> UI: Analysis Unavailable
        UI -->> Doctor: Display Appropriate Message
    end
```

## 9.6 3D Visualization Sequence

```mermaid
sequenceDiagram
    actor Doctor
    participant UI as Imaging Workspace
    participant Django as Django Backend
    participant DB as Database
    participant Storage as Output Storage
    participant VTK as VTK or vtk.js
    participant Three as Three.js
    Doctor ->> UI: Open 3D Workspace
    UI ->> Django: Request Visualization Data
    Django ->> DB: Verify Study and Output References
    DB -->> Django: Study and Result Metadata
    Django ->> Storage: Retrieve Required Data
    Storage -->> Django: Authorized File References
    Django -->> UI: Visualization Metadata and Data Access Information
    UI ->> VTK: Initialize Volume Visualization
    VTK ->> VTK: Prepare Volume Rendering
    VTK -->> UI: Rendered Volume

    opt Anatomical Surface Models Available
        UI ->> Three: Initialize 3D Scene
        Three ->> Three: Load Anatomical Meshes
        Three -->> UI: Rendered 3D Models
    end

    UI -->> Doctor: Display Interactive Visualization
    Doctor ->> UI: Rotate, Zoom or Select Structure
    UI ->> VTK: Update Volume View
    UI ->> Three: Update Scene Interaction
```

## 9.7 AI Assistant Sequence

```mermaid
sequenceDiagram
    actor Doctor
    participant UI as Assistant Interface
    participant Django as Django Backend
    participant Auth as Authorization Service
    participant DB as Database
    participant Context as Context Preparation
    participant AI as AI Assistant Service
    Doctor ->> UI: Submit Question
    UI ->> Django: Send Assistant Request
    Django ->> Auth: Validate User and Context Permissions
    Auth -->> Django: Access Result

    alt Authorized
        Django ->> DB: Retrieve Permitted Study Information
        DB -->> Django: Study Context
        Django ->> Context: Prepare Context
        Context -->> Django: Sanitized Context
        Django ->> AI: Send Question and Context
        AI ->> AI: Generate Response
        AI -->> Django: Assistant Response
        Django ->> DB: Store Permitted Conversation Data
        Django -->> UI: Return Response
        UI -->> Doctor: Display Answer
    else Unauthorized
        Django -->> UI: Reject Restricted Context
        UI -->> Doctor: Display Access Message
    end
```

---

# 10. Activity Diagrams

## 10.1 Overall Imaging Activity

```mermaid
flowchart TD
    A([Start])
    B[Login]
    C[Open Imaging Studies]
    D[Select Patient]
    E[Create or Select Study]
    F[Select Modality]
    G[Upload Imaging Data]
    H[Validate Input]
    I{Valid?}
    J[Show Error]
    K[Save Study]
    L[Request Processing]
    M[Execute Pipeline]
    N{Processing Successful?}
    O[Save Error and Status]
    P[Save Generated Outputs]
    Q[Open Imaging Viewer]
    R[Review Results]
    S([End])
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I -->|No| J
    J --> G
    I -->|Yes| K
    K --> L
    L --> M
    M --> N
    N -->|No| O
    N -->|Yes| P
    O --> S
    P --> Q
    Q --> R
    R --> S
```

## 10.2 Processing Job State Diagram

```mermaid
stateDiagram-v2
    [*] --> Pending
    Pending --> Validating
    Validating --> Queued: Input valid
    Validating --> Failed: Invalid input
    Queued --> Running
    Running --> Completed: Successful processing
    Running --> Failed: Processing error
    Pending --> Cancelled: Cancellation accepted
    Queued --> Cancelled: Cancellation accepted
    Running --> Cancelled: Supported cancellation
    Completed --> [*]
    Failed --> [*]
    Cancelled --> [*]
```

## 10.3 Imaging Study State Diagram

```mermaid
stateDiagram-v2
    [*] --> Created
    Created --> Uploading
    Uploading --> Uploaded: Upload successful
    Uploading --> UploadFailed: Upload failure
    UploadFailed --> Uploading: Retry
    Uploaded --> Validating
    Validating --> Ready: Valid study
    Validating --> Invalid: Validation failure
    Invalid --> Uploading: Correct and retry
    Ready --> Processing
    Processing --> Available: Processing completed
    Processing --> ProcessingFailed: Processing failure
    ProcessingFailed --> Processing: Retry
    Available --> Archived: Authorized archival
    Archived --> [*]
```

---

# 11. Data Flow Diagrams (DFD)

## 11.1 Context-Level DFD — Level 0

This diagram describes the complete MedSpatial system as one process.

```mermaid
flowchart LR
    ADMIN[Platform Administrator]
    ORG[Organization Administrator]
    DOC[Doctor]
    PAT[Patient]
    SYSTEM((MedSpatial System))
    DB[(Application Database)]
    STORAGE[(Imaging and Results Storage)]
    AI[AI Processing Services]
    ASSIST[AI Assistant Service]
    ADMIN -->|Administration Requests| SYSTEM
    SYSTEM -->|Administration Information| ADMIN
    ORG -->|Organization and Member Requests| SYSTEM
    SYSTEM -->|Organization Information| ORG
    DOC -->|Patient, Imaging and Processing Requests| SYSTEM
    SYSTEM -->|Studies, Results and Visualizations| DOC
    PAT -->|Authorized Result Requests| SYSTEM
    SYSTEM -->|Shared Information| PAT
    SYSTEM -->|Read and Write Records| DB
    DB -->|Stored Information| SYSTEM
    SYSTEM -->|Read and Write Imaging Files| STORAGE
    STORAGE -->|File References and Outputs| SYSTEM
    SYSTEM -->|Imaging Processing Requests| AI
    AI -->|Processing Results| SYSTEM
    SYSTEM -->|Authorized Questions and Context| ASSIST
    ASSIST -->|Generated Responses| SYSTEM
```

## 11.2 DFD Level 1 — Main System Processes

```mermaid
flowchart TB
    USER[Authenticated User]
    P1((1.0 Authentication and Access Control))
    P2((2.0 Patient and Organization Management))
    P3((3.0 Imaging Study Management))
    P4((4.0 Imaging Processing))
    P5((5.0 AI Analysis))
    P6((6.0 Visualization))
    P7((7.0 AI Assistant))
    D1[(D1 User and Organization Data)]
    D2[(D2 Patient Data)]
    D3[(D3 Imaging Study Metadata)]
    D4[(D4 Imaging File Storage)]
    D5[(D5 Processing History)]
    D6[(D6 AI Results)]
    D7[(D7 Generated Visualization Data)]
    USER --> P1
    P1 <--> D1
    USER --> P2
    P2 <--> D1
    P2 <--> D2
    USER --> P3
    P3 <--> D2
    P3 <--> D3
    P3 <--> D4
    P3 --> P4
    P4 <--> D4
    P4 <--> D5
    P4 --> D7
    P4 --> P5
    P5 <--> D6
    P5 --> D5
    USER --> P6
    P6 --> D7
    P6 --> D6
    USER --> P7
    P7 <--> D1
    P7 <--> D3
    P7 --> D5
```

## 11.3 DFD Level 2 — CT Processing

```mermaid
flowchart TD
    INPUT[Uploaded CT Study]
    P41((4.1 Validate DICOM Files))
    P42((4.2 Read DICOM Metadata))
    P43((4.3 Identify CT Series))
    P44((4.4 Load Image Slices))
    P45((4.5 Reconstruct Volume))
    P46((4.6 Preprocess CT Volume))
    P47((4.7 Execute Segmentation))
    P48((4.8 Save Outputs))
    P49((4.9 Update Processing Status))
    D1[(Imaging File Storage)]
    D2[(Study Metadata)]
    D3[(Processing History)]
    D4[(Generated Outputs)]
    INPUT --> P41
    P41 -->|Valid Input| P42
    P41 -->|Invalid Input| ERROR[Validation Error]
    P42 <--> D1
    P42 --> P43
    P43 --> P44
    P44 --> P45
    P45 --> P46
    P46 --> P47
    P47 --> P48
    P48 --> D4
    P48 --> D3
    P48 --> P49
    P49 --> D2
    P49 --> STATUS[Processing Result Available]
```

---

# 12. Component Diagram

## 12.1 Purpose

The component diagram describes the major software components and their dependencies.

```mermaid
flowchart TB
    subgraph CLIENT["Client / Browser"]
        WEB[MedSpatial Frontend]
        DASH[Dashboard Components]
        IMAGING[Imaging Workspace]
        VIEWER2D[2D Viewer]
        VIEWER3D[3D Viewer]
        THREE[Three.js]
        VTK[vtk.js]
    end

    subgraph DJANGO["Django Application"]
        URL[URL Routing]
        VIEWS[Views and Controllers]
        AUTH[Authentication and Permissions]
        USERS[User Services]
        ORG[Organization Services]
        DOC[Doctor Services]
        PAT[Patient Services]
        STUDY[Imaging Study Services]
        PROCESS[Processing Orchestration]
        RESULT[Results Services]
        HISTORY[History Services]
        ASSIST[Assistant Integration]
    end

    subgraph PROCESSING["Processing Services"]
        CT[CT Pipeline]
        MRI[MRI Pipeline]
        XRAY[X-ray Pipeline]
        PRE[Preprocessing]
        SEG[Segmentation]
        INF[Inference]
        REG[Model Registry]
        VOLUME[Volume Preparation]
    end

    subgraph PERSISTENCE["Persistence"]
        DB[(Relational Database)]
        FILES[(Imaging File Storage)]
        OUTPUT[(Processing Output Storage)]
    end

    WEB --> URL
    DASH --> WEB
    IMAGING --> WEB
    VIEWER2D --> IMAGING
    VIEWER3D --> IMAGING
    VIEWER3D --> THREE
    VIEWER3D --> VTK
    URL --> VIEWS
    VIEWS --> AUTH
    VIEWS --> USERS
    VIEWS --> ORG
    VIEWS --> DOC
    VIEWS --> PAT
    VIEWS --> STUDY
    STUDY --> PROCESS
    PROCESS --> CT
    PROCESS --> MRI
    PROCESS --> XRAY
    CT --> PRE
    MRI --> PRE
    XRAY --> PRE
    PRE --> SEG
    PRE --> INF
    SEG --> REG
    INF --> REG
    CT --> VOLUME
    MRI --> VOLUME
    PROCESS --> RESULT
    PROCESS --> HISTORY
    ASSIST --> DB
    USERS --> DB
    ORG --> DB
    DOC --> DB
    PAT --> DB
    STUDY --> DB
    STUDY --> FILES
    RESULT --> DB
    RESULT --> OUTPUT
    HISTORY --> DB
    VOLUME --> OUTPUT
```

---

# 13. Deployment Diagram

## 13.1 Purpose

The deployment diagram describes the expected deployment environment.

The exact production infrastructure may change, but the logical separation between the browser, Django application,
database, imaging storage, and AI processing environment should remain clear.

```mermaid
flowchart TB
    subgraph USER_DEVICE["User Device"]
        BROWSER[Web Browser]
        JS[JavaScript Runtime]
        WEBGL[WebGL Support]
    end

    subgraph APP_SERVER["Application Server"]
        DJANGO[Django Application]
        AUTH[Authentication]
        SERVICES[Application Services]
        API[Processing and Data Endpoints]
    end

    subgraph DATA_SERVER["Data Services"]
        DB[(Relational Database)]
        MEDIA[(Medical Imaging Storage)]
        RESULTS[(Generated Results Storage)]
    end

    subgraph AI_SERVER["AI / Processing Environment"]
        PYTHON[Python Processing Runtime]
        CT[CT Processing]
        MRI[MRI Processing]
        SEG[Segmentation Models]
        INF[Disease-Specific Inference]
        ASSIST[AI Assistant Service]
    end

    BROWSER --> DJANGO
    JS --> WEBGL
    BROWSER --> JS
    DJANGO --> AUTH
    DJANGO --> SERVICES
    DJANGO --> API
    SERVICES --> DB
    SERVICES --> MEDIA
    SERVICES --> RESULTS
    API --> PYTHON
    PYTHON --> CT
    PYTHON --> MRI
    PYTHON --> SEG
    PYTHON --> INF
    PYTHON --> ASSIST
    CT --> MEDIA
    MRI --> MEDIA
    SEG --> RESULTS
    INF --> RESULTS
```

## 13.2 Deployment Considerations

- The frontend must work in a modern browser with WebGL support for advanced 3D visualization.
- The Django application handles application logic and access control.
- Imaging processing may require separate worker processes or processing services.
- Large imaging datasets require suitable storage and transfer handling.
- AI models may require substantial memory and compute resources.
- Processing jobs should not block normal web requests during long-running operations.
- The deployment environment should be designed around the actual hardware available for the MVP demonstration.
- The final SRS should identify the minimum supported hardware and software requirements after implementation testing.

---

# 14. Functional Requirements

The following requirements describe the complete planned MVP.

Requirement identifiers should be retained in the SRS and linked to their corresponding use cases and test cases.

## 14.1 Authentication and Authorization Requirements

| ID         | Requirement                                                                                     |
|------------|-------------------------------------------------------------------------------------------------|
| FR-AUTH-01 | The system shall allow authorized users to log in.                                              |
| FR-AUTH-02 | The system shall allow authenticated users to log out.                                          |
| FR-AUTH-03 | The system shall validate user credentials.                                                     |
| FR-AUTH-04 | The system shall restrict access to protected pages.                                            |
| FR-AUTH-05 | The system shall enforce role-based permissions.                                                |
| FR-AUTH-06 | The system shall enforce organization-level access restrictions where applicable.               |
| FR-AUTH-07 | The system shall prevent unauthorized access to patient imaging information.                    |
| FR-AUTH-08 | The system shall maintain authenticated user sessions.                                          |
| FR-AUTH-09 | The system shall prevent inactive or unauthorized users from accessing protected functionality. |

## 14.2 Organization Requirements

| ID        | Requirement                                                                          |
|-----------|--------------------------------------------------------------------------------------|
| FR-ORG-01 | The system shall allow authorized administrators to create organizations.            |
| FR-ORG-02 | The system shall allow authorized administrators to update organization information. |
| FR-ORG-03 | The system shall maintain organization membership.                                   |
| FR-ORG-04 | The system shall associate authorized doctors with organizations.                    |
| FR-ORG-05 | The system shall restrict organization data according to permissions.                |
| FR-ORG-06 | The system shall display organization information to authorized members.             |

## 14.3 Doctor Requirements

| ID        | Requirement                                                                |
|-----------|----------------------------------------------------------------------------|
| FR-DOC-01 | The system shall maintain doctor profiles.                                 |
| FR-DOC-02 | The system shall allow authorized users to update doctor information.      |
| FR-DOC-03 | The system shall associate doctors with organizations.                     |
| FR-DOC-04 | The system shall maintain doctor account status.                           |
| FR-DOC-05 | The system shall restrict doctor access according to assigned permissions. |

## 14.4 Patient Requirements

| ID        | Requirement                                                                 |
|-----------|-----------------------------------------------------------------------------|
| FR-PAT-01 | The system shall allow authorized users to create patient records.          |
| FR-PAT-02 | The system shall allow authorized users to update patient records.          |
| FR-PAT-03 | The system shall allow authorized users to search for patients.             |
| FR-PAT-04 | The system shall display patient details to authorized users.               |
| FR-PAT-05 | The system shall associate imaging studies with patients.                   |
| FR-PAT-06 | The system shall prevent unauthorized users from accessing patient records. |

## 14.5 Imaging Study Requirements

| ID        | Requirement                                                                       |
|-----------|-----------------------------------------------------------------------------------|
| FR-IMG-01 | The system shall allow authorized users to create imaging studies.                |
| FR-IMG-02 | The system shall support CT imaging studies.                                      |
| FR-IMG-03 | The system shall support MRI imaging studies.                                     |
| FR-IMG-04 | The system shall support X-ray image uploads.                                     |
| FR-IMG-05 | The system shall validate supported imaging formats.                              |
| FR-IMG-06 | The system shall read relevant imaging metadata.                                  |
| FR-IMG-07 | The system shall associate each study with a patient.                             |
| FR-IMG-08 | The system shall associate each study with an organization where applicable.      |
| FR-IMG-09 | The system shall maintain imaging study status.                                   |
| FR-IMG-10 | The system shall allow authorized users to view existing studies.                 |
| FR-IMG-11 | The system shall maintain references to uploaded imaging files.                   |
| FR-IMG-12 | The system shall support multiple imaging series within a study where applicable. |

## 14.6 CT Requirements

| ID       | Requirement                                                                        |
|----------|------------------------------------------------------------------------------------|
| FR-CT-01 | The system shall accept supported CT DICOM input.                                  |
| FR-CT-02 | The system shall validate CT imaging input.                                        |
| FR-CT-03 | The system shall read CT DICOM metadata.                                           |
| FR-CT-04 | The system shall identify supported CT series.                                     |
| FR-CT-05 | The system shall load CT image slices.                                             |
| FR-CT-06 | The system shall reconstruct a volumetric representation from supported CT slices. |
| FR-CT-07 | The system shall perform required CT preprocessing.                                |
| FR-CT-08 | The system shall generate a volume suitable for visualization.                     |
| FR-CT-09 | The system shall support the configured anatomical segmentation workflow.          |
| FR-CT-10 | The system shall store generated CT processing outputs.                            |
| FR-CT-11 | The system shall associate CT outputs with their source study.                     |
| FR-CT-12 | The system shall maintain CT processing status and history.                        |

## 14.7 MRI Requirements

| ID        | Requirement                                                                  |
|-----------|------------------------------------------------------------------------------|
| FR-MRI-01 | The system shall accept supported MRI imaging input.                         |
| FR-MRI-02 | The system shall validate MRI imaging input.                                 |
| FR-MRI-03 | The system shall read relevant MRI metadata.                                 |
| FR-MRI-04 | The system shall identify supported MRI series.                              |
| FR-MRI-05 | The system shall load MRI image data.                                        |
| FR-MRI-06 | The system shall apply MRI-specific preprocessing.                           |
| FR-MRI-07 | The system shall reconstruct an MRI volumetric representation.               |
| FR-MRI-08 | The system shall support compatible MRI segmentation models when integrated. |
| FR-MRI-09 | The system shall save generated MRI outputs.                                 |
| FR-MRI-10 | The system shall associate MRI outputs with their source study.              |
| FR-MRI-11 | The system shall maintain MRI processing history.                            |
| FR-MRI-12 | The system shall make supported MRI results available for visualization.     |

## 14.8 X-ray Requirements

| ID       | Requirement                                                                    |
|----------|--------------------------------------------------------------------------------|
| FR-XR-01 | The system shall allow authorized users to upload supported X-ray images.      |
| FR-XR-02 | The system shall validate uploaded X-ray files.                                |
| FR-XR-03 | The system shall store X-ray image metadata.                                   |
| FR-XR-04 | The system shall display uploaded X-ray images.                                |
| FR-XR-05 | The system shall provide image zoom and pan functionality.                     |
| FR-XR-06 | The system shall support configured image enhancement functionality.           |
| FR-XR-07 | The system shall support compatible disease-specific analysis when integrated. |

## 14.9 Segmentation Requirements

| ID        | Requirement                                                                                     |
|-----------|-------------------------------------------------------------------------------------------------|
| FR-SEG-01 | The system shall support anatomical segmentation for compatible imaging modalities.             |
| FR-SEG-02 | The system shall execute the configured segmentation model.                                     |
| FR-SEG-03 | The system shall generate segmentation outputs.                                                 |
| FR-SEG-04 | The system shall preserve the relationship between segmentation output and source study.        |
| FR-SEG-05 | The system shall store segmentation metadata.                                                   |
| FR-SEG-06 | The system shall support inspection of available anatomical structures.                         |
| FR-SEG-07 | The system shall make compatible segmentation outputs available to the visualization workspace. |
| FR-SEG-08 | The system shall record segmentation failures.                                                  |
| FR-SEG-09 | The system shall record the model and version used where available.                             |

## 14.10 Disease-Specific AI Requirements

| ID       | Requirement                                                                        |
|----------|------------------------------------------------------------------------------------|
| FR-AI-01 | The system shall provide selected disease-specific AI analysis workflows.          |
| FR-AI-02 | The system shall identify the supported modality for each analysis.                |
| FR-AI-03 | The system shall validate input compatibility before inference.                    |
| FR-AI-04 | The system shall load the selected compatible model.                               |
| FR-AI-05 | The system shall execute the configured inference process.                         |
| FR-AI-06 | The system shall validate generated inference outputs.                             |
| FR-AI-07 | The system shall store inference results.                                          |
| FR-AI-08 | The system shall associate inference results with the source imaging study.        |
| FR-AI-09 | The system shall retain relevant model version metadata.                           |
| FR-AI-10 | The system shall display AI-assisted results to authorized users.                  |
| FR-AI-11 | The system shall record inference failures.                                        |
| FR-AI-12 | The system shall distinguish AI-assisted output from confirmed clinical diagnosis. |

## 14.11 Visualization Requirements

| ID        | Requirement                                                                                              |
|-----------|----------------------------------------------------------------------------------------------------------|
| FR-VIS-01 | The system shall provide a 2D imaging viewer.                                                            |
| FR-VIS-02 | The system shall allow users to navigate supported imaging slices.                                       |
| FR-VIS-03 | The system shall provide zoom functionality.                                                             |
| FR-VIS-04 | The system shall provide pan functionality.                                                              |
| FR-VIS-05 | The system shall provide a 3D visualization workspace for supported volumes.                             |
| FR-VIS-06 | The system shall render compatible volumetric data using the selected visualization engine.              |
| FR-VIS-07 | The system shall support interactive 3D rotation.                                                        |
| FR-VIS-08 | The system shall support 3D zoom and camera controls.                                                    |
| FR-VIS-09 | The system shall display compatible anatomical segmentation outputs.                                     |
| FR-VIS-10 | The system shall allow users to show or hide supported structures.                                       |
| FR-VIS-11 | The system shall support opacity adjustments where applicable.                                           |
| FR-VIS-12 | The system shall support interaction with anatomical structures.                                         |
| FR-VIS-13 | The system shall preserve the relationship between source imaging data and generated visualization data. |
| FR-VIS-14 | The system shall display relevant visualization metadata.                                                |

## 14.12 AI Assistant Requirements

| ID         | Requirement                                                                   |
|------------|-------------------------------------------------------------------------------|
| FR-ASST-01 | The system shall provide an AI assistant interface.                           |
| FR-ASST-02 | The system shall allow authorized users to submit questions.                  |
| FR-ASST-03 | The system shall provide anatomy-related explanations.                        |
| FR-ASST-04 | The system shall provide explanations of supported imaging terminology.       |
| FR-ASST-05 | The system shall provide explanations of available processing results.        |
| FR-ASST-06 | The system shall use only permitted contextual information.                   |
| FR-ASST-07 | The system shall enforce access restrictions when retrieving imaging context. |
| FR-ASST-08 | The system shall display generated assistant responses.                       |
| FR-ASST-09 | The system shall support conversation history where enabled.                  |
| FR-ASST-10 | The system shall communicate limitations of AI-generated medical information. |

## 14.13 Processing History and Results Requirements

| ID        | Requirement                                                                       |
|-----------|-----------------------------------------------------------------------------------|
| FR-HIS-01 | The system shall create a processing record for each processing request.          |
| FR-HIS-02 | The system shall maintain processing status.                                      |
| FR-HIS-03 | The system shall record processing timestamps.                                    |
| FR-HIS-04 | The system shall record processing type.                                          |
| FR-HIS-05 | The system shall associate processing records with imaging studies.               |
| FR-HIS-06 | The system shall associate generated outputs with processing records.             |
| FR-HIS-07 | The system shall record processing failures.                                      |
| FR-HIS-08 | The system shall retain available model metadata.                                 |
| FR-HIS-09 | The system shall allow authorized users to review previous processing operations. |
| FR-HIS-10 | The system shall provide access to available generated results.                   |

---

# 15. Non-Functional Requirements

Non-functional requirements define the quality attributes and operational expectations of MedSpatial.

The following values are proposed targets and should be confirmed through implementation testing and hardware
evaluation.

## 15.1 Security

| ID         | Requirement                                                                        |
|------------|------------------------------------------------------------------------------------|
| NFR-SEC-01 | The system shall protect authenticated functionality from unauthorized access.     |
| NFR-SEC-02 | The system shall enforce role-based and resource-level permissions.                |
| NFR-SEC-03 | The system shall protect patient and medical imaging information.                  |
| NFR-SEC-04 | The system shall use secure password handling.                                     |
| NFR-SEC-05 | The system shall validate uploaded files before processing.                        |
| NFR-SEC-06 | The system shall prevent unauthorized access to generated imaging outputs.         |
| NFR-SEC-07 | The system shall protect sensitive application configuration and credentials.      |
| NFR-SEC-08 | The system shall use secure transport for production deployment.                   |
| NFR-SEC-09 | The system shall validate user access before retrieving study-specific AI context. |
| NFR-SEC-10 | The system shall maintain appropriate activity and processing records.             |

## 15.2 Performance

| ID         | Requirement                                                                         |
|------------|-------------------------------------------------------------------------------------|
| NFR-PER-01 | Normal dashboard operations should complete without unnecessary delays.             |
| NFR-PER-02 | Large imaging uploads shall provide appropriate progress feedback where supported.  |
| NFR-PER-03 | Long-running AI and imaging operations shall not block normal web request handling. |
| NFR-PER-04 | The system shall provide processing status information for long-running operations. |
| NFR-PER-05 | The 3D viewer shall provide usable interaction on supported hardware.               |
| NFR-PER-06 | Imaging data retrieval shall avoid unnecessary repeated transfers.                  |
| NFR-PER-07 | The application shall use suitable strategies for large medical imaging datasets.   |

## 15.3 Reliability

| ID         | Requirement                                                                        |
|------------|------------------------------------------------------------------------------------|
| NFR-REL-01 | The system shall record failed processing operations.                              |
| NFR-REL-02 | The system shall not mark incomplete processing as successful.                     |
| NFR-REL-03 | The system shall preserve references between source studies and generated outputs. |
| NFR-REL-04 | The system shall handle invalid imaging inputs safely.                             |
| NFR-REL-05 | The system shall handle unavailable AI models gracefully.                          |
| NFR-REL-06 | The system shall maintain processing state consistently.                           |
| NFR-REL-07 | The system shall provide clear error messages for failed operations.               |

## 15.4 Usability

| ID         | Requirement                                                                  |
|------------|------------------------------------------------------------------------------|
| NFR-USA-01 | The system shall provide a consistent dashboard interface.                   |
| NFR-USA-02 | The interface shall be understandable to authorized medical professionals.   |
| NFR-USA-03 | Imaging workflows shall be organized into clear steps.                       |
| NFR-USA-04 | The 2D and 3D viewers shall provide intuitive controls.                      |
| NFR-USA-05 | The system shall display clear processing status information.                |
| NFR-USA-06 | The system shall provide readable typography and accessible visual contrast. |
| NFR-USA-07 | The system shall provide responsive layouts for supported screen sizes.      |

## 15.5 Scalability

| ID         | Requirement                                                                                                            |
|------------|------------------------------------------------------------------------------------------------------------------------|
| NFR-SCA-01 | The system shall support the addition of new imaging processing pipelines.                                             |
| NFR-SCA-02 | The system shall support integration of additional AI models.                                                          |
| NFR-SCA-03 | The system shall support additional visualization functionality without replacing the existing application foundation. |
| NFR-SCA-04 | The system shall support growth in imaging study records.                                                              |
| NFR-SCA-05 | The system shall support separation of long-running processing workloads from web request handling.                    |

## 15.6 Maintainability

| ID         | Requirement                                                                                  |
|------------|----------------------------------------------------------------------------------------------|
| NFR-MAI-01 | The system shall maintain modular application responsibilities.                              |
| NFR-MAI-02 | Imaging pipelines shall have clearly defined interfaces.                                     |
| NFR-MAI-03 | AI model configuration shall be maintainable independently of unrelated application modules. |
| NFR-MAI-04 | The system shall maintain appropriate technical documentation.                               |
| NFR-MAI-05 | The system shall support testing of individual processing components.                        |
| NFR-MAI-06 | Frontend components shall follow a consistent design system.                                 |

## 15.7 Compatibility

| ID         | Requirement                                                                                                   |
|------------|---------------------------------------------------------------------------------------------------------------|
| NFR-COM-01 | The system shall support modern browsers.                                                                     |
| NFR-COM-02 | The visualization interface shall require supported WebGL capabilities where needed.                          |
| NFR-COM-03 | The system shall support the imaging formats explicitly listed in the final implementation specification.     |
| NFR-COM-04 | The system shall use compatible Python and imaging-library versions.                                          |
| NFR-COM-05 | The system shall provide appropriate feedback when required browser or hardware capabilities are unavailable. |

## 15.8 Privacy and Medical Safety

| ID         | Requirement                                                                               |
|------------|-------------------------------------------------------------------------------------------|
| NFR-PRI-01 | Patient information shall only be accessible to authorized users.                         |
| NFR-PRI-02 | AI assistant context shall be limited to authorized information.                          |
| NFR-PRI-03 | The system shall avoid unnecessary exposure of sensitive imaging metadata.                |
| NFR-PRI-04 | AI-generated information shall be identified as AI-assisted.                              |
| NFR-PRI-05 | The system shall not represent an unvalidated AI output as a confirmed medical diagnosis. |
| NFR-PRI-06 | The system shall preserve traceability between AI outputs and their source studies.       |

---

# 16. Imaging Data Processing Architecture

## 16.1 Modality-Aware Processing

MedSpatial must use separate modality-aware processing paths.

CT, MRI, and X-ray have different data characteristics and preprocessing requirements.

A common orchestration interface can be used to manage processing requests, but the internal processing operations must
be modality-specific.

```mermaid
flowchart TD
    A[Imaging Study]
    B[Identify Modality]
    C{Modality}
    CT[CT Pipeline]
    MRI[MRI Pipeline]
    XR[X-ray Pipeline]
    C --> CT
    C --> MRI
    C --> XR
    CT --> CTP[CT-Specific Preprocessing]
    MRI --> MRIP[MRI-Specific Preprocessing]
    XR --> XRP[X-ray Image Preprocessing]
    CTP --> CV[CT Volume]
    MRIP --> MV[MRI Volume]
    XRP --> XV[2D X-ray Image]
    CV --> SEG[Compatible Segmentation]
    MV --> MSEG[Compatible MRI Segmentation]
    XV --> XAI[Compatible X-ray AI Analysis]
    SEG --> VIS[Visualization Preparation]
    MSEG --> VIS
    XAI --> RESULT[AI Results]
    VIS --> VIEW[Imaging Viewer]
    RESULT --> VIEW
```

## 16.2 Processing Pipeline Responsibilities

Each pipeline should provide a consistent high-level workflow:

1. Validate input.
2. Load source imaging data.
3. Read required metadata.
4. Apply modality-specific preprocessing.
5. Execute required processing operations.
6. Validate generated outputs.
7. Save outputs.
8. Return processing metadata.
9. Report success or failure.

## 16.3 CT Processing

The CT pipeline is the reference implementation for the initial MVP.

The CT workflow must preserve relevant spatial information, including:

- Image dimensions.
- Voxel spacing.
- Image orientation.
- Image origin.
- Slice ordering.
- Relevant DICOM metadata.

Volume reconstruction and segmentation must preserve the spatial relationship between source data and generated outputs.

## 16.4 MRI Processing

MRI processing must account for modality-specific characteristics.

The system should not assume that MRI image values have the same physical meaning as CT Hounsfield units.

MRI preprocessing should be selected according to the supported sequence and model requirements.

## 16.5 X-ray Processing

X-ray processing is primarily based on 2D image data.

The system may perform compatible image preprocessing and disease-specific analysis, but it should not assume that a
single 2D projection provides the same volumetric information as CT or MRI.

---

# 17. 3D Visualization Architecture

## 17.1 Visualization Data Flow

```mermaid
flowchart TD
    A[Source Imaging Study]
    B[Processed Volume]
    C[Visualization Data Preparation]
    D{Visualization Type}
    E[Volume Rendering]
    F[Surface Mesh Generation]
    G[Segmentation Mask Preparation]
    H[VTK / vtk.js]
    I[Three.js]
    J[Interactive Imaging Workspace]
    K[User Interaction]
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    D --> G
    E --> H
    F --> I
    G --> H
    G --> I
    H --> J
    I --> J
    J --> K
```

## 17.2 Required 3D Interactions

The 3D workspace should support:

- Rotate.
- Zoom.
- Pan.
- Reset camera.
- Change viewing orientation.
- Select structures.
- Show and hide anatomical structures.
- Adjust opacity.
- Inspect model information.
- Switch between available visualization modes.

## 17.3 Relationship Between 2D and 3D

The imaging workspace should maintain a clear relationship between the original images and the reconstructed
visualization.

Where supported, users should be able to:

- Navigate the original slices.
- View the corresponding volume.
- Inspect segmentation overlays.
- Explore anatomical surface models.
- Compare generated outputs with the original imaging data.

## 17.4 Visualization Performance

The system should consider:

- Volume dimensions.
- Image resolution.
- Voxel spacing.
- GPU memory.
- Browser WebGL capabilities.
- Model complexity.
- Texture and mesh size.
- Data transfer size.

Large datasets may require resampling, level-of-detail techniques, or progressive loading.

These operations must preserve clinically relevant spatial information to the extent required by the supported workflow.

---

# 18. Model Management and AI Integration

## 18.1 Model Categories

MedSpatial distinguishes between the following model categories:

### Anatomical Segmentation Models

Used to identify anatomical structures.

Example:

- TotalSegmentator for supported CT anatomical segmentation workflows.

### Disease-Specific Models

Used to perform selected disease-specific detection or classification tasks.

The exact models and conditions must be finalized after evaluating:

- Available pretrained models.
- Dataset availability.
- Modality compatibility.
- Model licensing.
- Hardware requirements.
- Expected inference performance.
- Evaluation methodology.

### AI Assistant Models

Used to generate contextual explanations and educational responses.

These models are separate from image segmentation and disease-specific inference models.

## 18.2 Model Management Requirements

The system should maintain the following metadata where applicable:

- Model name.
- Model type.
- Version.
- Supported modality.
- Supported task.
- Model configuration.
- Model location or reference.
- Active status.
- Execution requirements.
- Output format.
- Evaluation information.

## 18.3 Model Execution Flow

```mermaid
flowchart TD
    A[Processing Request]
    B[Identify Requested Task]
    C[Find Compatible Model]
    D{Model Available?}
    E[Return Model Unavailable]
    F[Validate Modality]
    G[Prepare Model Input]
    H[Load Model]
    I[Run Inference]
    J[Validate Output]
    K[Save Results]
    L[Record Model Version]
    M[Return Result]
    A --> B
    B --> C
    C --> D
    D -->|No| E
    D -->|Yes| F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
```

---

# 19. Processing Error Handling

The system must handle processing errors explicitly.

## 19.1 Possible Errors

- Unsupported file format.
- Invalid DICOM data.
- Missing required metadata.
- Inconsistent series.
- Unsupported modality.
- Insufficient image data.
- Processing service unavailable.
- AI model unavailable.
- GPU or memory limitations.
- Segmentation failure.
- Inference failure.
- Output storage failure.
- Visualization initialization failure.
- Browser WebGL unavailable.

## 19.2 Error Handling Flow

```mermaid
flowchart TD
    A[Processing Request]
    B[Validate Input]
    C{Valid?}
    D[Record Validation Failure]
    E[Execute Pipeline]
    F{Execution Successful?}
    G[Validate Output]
    H{Output Valid?}
    I[Save Output]
    J{Storage Successful?}
    K[Mark Completed]
    L[Record Processing Failure]
    M[Display Error to User]
    N[End]
    A --> B
    B --> C
    C -->|No| D
    D --> M
    C -->|Yes| E
    E --> F
    F -->|No| L
    F -->|Yes| G
    G --> H
    H -->|No| L
    H -->|Yes| I
    I --> J
    J -->|No| L
    J -->|Yes| K
    K --> N
    L --> M
    M --> N
```

The system must not display a successful result if the required processing or storage operation failed.

---

# 20. Security and Access Control Architecture

## 20.1 Access Control Principles

The system must follow these principles:

1. Authentication is required for protected operations.
2. Users can access only resources permitted by their role and relationships.
3. Organization-level data must be isolated appropriately.
4. Patient records must be protected.
5. Imaging files must not be exposed through unrestricted public paths.
6. AI assistant requests must enforce the same access rules as normal study requests.
7. Processing outputs must remain associated with their source studies.
8. Sensitive configuration must not be exposed through the frontend.

## 20.2 Authorization Flow

```mermaid
flowchart TD
    A[User Requests Resource]
    B[Authenticate User]
    C{Authenticated?}
    D[Reject Request]
    E[Identify User Role]
    F[Identify Resource]
    G[Check Organization Relationship]
    H[Check Resource Permission]
    I{Authorized?}
    J[Return Access Denied]
    K[Allow Operation]
    L[Record Relevant Activity]
    A --> B
    B --> C
    C -->|No| D
    C -->|Yes| E
    E --> F
    F --> G
    G --> H
    H --> I
    I -->|No| J
    I -->|Yes| K
    K --> L
```

---

# 21. Frontend Architecture and UI Design

## 21.1 Frontend Direction

The MedSpatial frontend will use the selected Zengnia-inspired dashboard design.

The purpose of adapting the frontend is to provide a professional medical technology interface without changing the
existing MedSpatial backend architecture.

The frontend must be redesigned around imaging workflows rather than copying unrelated business modules from the
reference project.

## 21.2 Frontend Components

The frontend should include:

- Main application layout.
- Sidebar navigation.
- Header and topbar.
- Dashboard cards.
- Data tables.
- Search and filtering.
- Forms.
- Patient detail views.
- Imaging study detail views.
- Upload interfaces.
- Processing status components.
- Imaging viewers.
- 3D visualization workspace.
- Segmentation controls.
- AI analysis result cards.
- AI assistant panel.
- Processing history.

## 21.3 Suggested Navigation Structure

```text
MedSpatial
│
├── Dashboard
│
├── Workspace
│   ├── Imaging Studies
│   ├── Upload Imaging
│   ├── Processing History
│   └── Results
│
├── Patients
│   ├── Patient List
│   └── Patient Details
│
├── AI & Visualization
│   ├── CT Workspace
│   ├── MRI Workspace
│   ├── X-ray Viewer
│   ├── 3D Anatomy Viewer
│   ├── Segmentation Results
│   └── Disease-Specific Analysis
│
├── AI Assistant
│
├── Organization
│   ├── Organization Profile
│   ├── Doctors
│   └── Members
│
└── Settings
    ├── Profile
    └── Account Settings
```

The actual navigation must respect user permissions. Items unavailable to a particular role should not be displayed as
accessible features.

## 21.4 Imaging Workspace Layout

The imaging workspace should prioritize the medical imaging content.

Suggested layout:

```text
+--------------------------------------------------------------+
| MedSpatial Header                              User Profile  |
+----------------+---------------------------------------------+
|                | Study Information                           |
| Sidebar        +---------------------------------------------+
|                |                                             |
| Dashboard      | 2D Imaging Viewer       3D Visualization     |
| Patients       |                                             |
| Studies        | +-------------------+  +------------------+ |
| Processing     | |                   |  |                  | |
| Results        | |   Image Slices    |  |  3D Volume       | |
| AI Assistant   | |                   |  |  Rendering       | |
| Settings       | +-------------------+  +------------------+ |
|                |                                             |
|                +---------------------------------------------+
|                | Segmentation / Processing / Metadata        |
+----------------+---------------------------------------------+
```

This is a conceptual layout. The final UI may use tabs, split panels, resizable regions, or a dedicated full-screen
imaging workspace.

## 21.5 UI Design Requirements

- Professional medical technology appearance.
- Consistent typography.
- Readable text and labels.
- Clear visual hierarchy.
- Responsive dashboard.
- Consistent spacing.
- Accessible color contrast.
- Clear processing states.
- Minimal unnecessary interface elements.
- Dedicated space for imaging visualization.
- Consistent forms and tables.
- Clear separation between management screens and imaging workspaces.

---

# 22. Testing Requirements

The SRS should include testing requirements for all major modules.

## 22.1 Authentication Testing

- Valid login.
- Invalid login.
- Inactive account.
- Unauthorized access.
- Session expiration.
- Logout.

## 22.2 Patient and Organization Testing

- Organization creation.
- Organization update.
- Member access.
- Doctor association.
- Patient creation.
- Patient search.
- Patient access restrictions.

## 22.3 Imaging Upload Testing

- Valid CT upload.
- Invalid CT upload.
- Valid MRI upload.
- Invalid MRI upload.
- Valid X-ray upload.
- Unsupported format.
- Large file handling.
- Missing metadata.
- Multiple series handling.

## 22.4 CT Pipeline Testing

- DICOM loading.
- Series identification.
- Volume reconstruction.
- Spatial metadata preservation.
- Preprocessing.
- Segmentation execution.
- Output generation.
- Failure handling.

## 22.5 MRI Pipeline Testing

- MRI loading.
- Series identification.
- Preprocessing.
- Volume reconstruction.
- Segmentation compatibility.
- Output generation.
- Failure handling.

## 22.6 Visualization Testing

- 2D slice loading.
- Slice navigation.
- Volume rendering.
- 3D rotation.
- Zoom.
- Pan.
- Segmentation overlay.
- Structure visibility.
- Large-volume handling.
- Unsupported WebGL handling.

## 22.7 AI Testing

- Model availability.
- Modality compatibility.
- Inference execution.
- Output validation.
- Result storage.
- Model version tracking.
- AI assistant access control.
- AI response handling.

## 22.8 Integration Testing

- Upload to processing.
- Processing to visualization.
- Segmentation to visualization.
- AI inference to result management.
- Patient-to-study relationships.
- Study-to-processing relationships.
- Processing-to-output relationships.
- User authorization across all workflows.

---

# 23. Requirements Traceability Matrix

The following matrix maps the main requirements to system modules and diagram references.

| Requirement Area        | Main Module         | Relevant Diagrams               |
|-------------------------|---------------------|---------------------------------|
| Authentication          | Authentication      | Use Case, Sequence, Activity    |
| Organization management | Organizations       | ERD, Class, Use Case            |
| Doctor management       | Doctors             | ERD, Class, Use Case            |
| Patient management      | Patients            | ERD, Class, Use Case            |
| Imaging studies         | Imaging Studies     | ERD, Class, Use Case, Sequence  |
| CT processing           | CT Pipeline         | Activity, Sequence, DFD         |
| MRI processing          | MRI Pipeline        | Activity, Sequence, DFD         |
| X-ray processing        | X-ray Pipeline      | Activity, DFD                   |
| Anatomical segmentation | Segmentation        | ERD, Class, Sequence            |
| Disease-specific AI     | AI Inference        | ERD, Class, Sequence            |
| AI assistant            | AI Assistant        | Use Case, Class, Sequence       |
| 2D visualization        | Imaging Viewer      | Component, Sequence             |
| 3D visualization        | Visualization       | Component, Sequence, Deployment |
| Processing history      | History             | ERD, Class, Sequence            |
| Security                | Access Control      | Activity, Deployment            |
| Error handling          | Processing Services | Activity, State                 |

---

# 24. Recommended SRS Diagram Checklist

The following diagrams should be considered when preparing the final SRS.

## 24.1 Essential Diagrams

- [ ] System Context Diagram
- [ ] Overall System Architecture Diagram
- [ ] Use Case Diagram
- [ ] Use Case Descriptions
- [ ] Conceptual ER Diagram
- [ ] Logical Database ER Diagram
- [ ] UML Class Diagram
- [ ] Authentication Sequence Diagram
- [ ] Imaging Upload Sequence Diagram
- [ ] CT Processing Sequence Diagram
- [ ] MRI Processing Sequence Diagram
- [ ] Disease-Specific AI Sequence Diagram
- [ ] AI Assistant Sequence Diagram
- [ ] 3D Visualization Sequence Diagram
- [ ] Overall Imaging Activity Diagram
- [ ] CT Processing Activity Diagram
- [ ] MRI Processing Activity Diagram
- [ ] Processing Job State Diagram
- [ ] Imaging Study State Diagram
- [ ] DFD Level 0
- [ ] DFD Level 1
- [ ] DFD Level 2 for CT
- [ ] DFD Level 2 for MRI
- [ ] Component Diagram
- [ ] Deployment Diagram

## 24.2 Additional Useful Diagrams

- [ ] Frontend Navigation Diagram
- [ ] Imaging Data Flow Diagram
- [ ] Model Management Diagram
- [ ] AI Assistant Data Flow Diagram
- [ ] Security and Authorization Flow
- [ ] Visualization Data Flow
- [ ] Processing Error Handling Diagram

## 24.3 Diagram Selection Guidance

Not every diagram must be included in the final SRS.

The team should select diagrams based on the SRS structure and university documentation requirements.

Recommended priorities:

**High priority:**

1. Use Case Diagram.
2. ER Diagram.
3. System Architecture Diagram.
4. Class Diagram.
5. Sequence Diagrams.
6. Activity Diagrams.
7. Functional and Non-Functional Requirements.

**Additional technical documentation:**

1. DFD Level 0, 1 and 2.
2. Component Diagram.
3. Deployment Diagram.
4. State Diagrams.
5. Data Flow and Visualization Diagrams.

---

# 25. Important Scope Boundaries

To keep the MVP focused, the following systems are outside the intended scope unless explicitly approved as future
extensions.

## 25.1 Not Included

- Hospital management system.
- Pharmacy management.
- Medical billing system.
- Insurance claim management.
- Telemedicine appointment platform.
- Hospital inventory management.
- General-purpose electronic health record replacement.
- Full hospital administration suite.

## 25.2 Included

- Organization and doctor management required by the imaging platform.
- Patient records required for imaging study association.
- Medical imaging study management.
- CT processing.
- MRI processing.
- X-ray image support.
- Anatomical segmentation.
- Selected disease-specific AI analysis.
- AI-assisted explanations.
- 2D imaging visualization.
- 3D volumetric visualization.
- Processing history.
- Results management.

The distinction is important: patient and organization management exist to support the medical imaging workflow. They
are not intended to turn MedSpatial into a general-purpose hospital management system.

---

# 26. Current Development Status vs Complete MVP

This section is included to prevent confusion between existing implementation and the final system requirements.

| Component                 | Current Position                       | Complete MVP Target                                 |
|---------------------------|----------------------------------------|-----------------------------------------------------|
| Django backend foundation | Established                            | Preserve and extend where necessary                 |
| Authentication            | Foundation implemented                 | Complete authorization workflow                     |
| Organizations             | Implemented foundation                 | Finalize UI and integration                         |
| Doctors                   | Implemented foundation                 | Finalize UI and integration                         |
| Patients                  | Implemented foundation                 | Complete imaging workflow integration               |
| CT pipeline               | Initial implementation completed       | Finalize complete CT processing workflow            |
| MRI pipeline              | Not completed                          | Implement MRI processing                            |
| X-ray                     | Not completed                          | Implement 2D X-ray workflow                         |
| Anatomical segmentation   | Initial CT integration                 | Complete supported segmentation workflows           |
| Disease-specific AI       | Not completed                          | Integrate selected models                           |
| AI assistant              | Not completed                          | Implement contextual assistant                      |
| 2D viewer                 | Requires complete workflow integration | Complete imaging viewer                             |
| VTK/vtk.js                | Future implementation                  | Integrate medical volume visualization              |
| Three.js                  | Future implementation                  | Integrate interactive 3D scene and anatomy models   |
| Processing history        | Foundation / planned integration       | Complete tracking and result association            |
| Results management        | Foundation / planned integration       | Complete results workflow                           |
| Frontend design           | Being enhanced                         | Complete MedSpatial dashboard and imaging workspace |

The table should be updated as development progresses.

---

# 27. Final MVP Acceptance Criteria

The complete MedSpatial MVP should be considered functionally complete when the following criteria are satisfied.

## 27.1 User and Organization Management

- Authorized users can log in.
- Permissions are enforced.
- Organization information is available to authorized users.
- Doctors can be associated with organizations.
- Patients can be managed.

## 27.2 Imaging Study Management

- Authorized users can create imaging studies.
- CT, MRI, and X-ray input can be uploaded in supported formats.
- Imaging files are validated.
- Studies are associated with patients.
- Study metadata is maintained.

## 27.3 CT Functionality

- Supported CT DICOM studies can be loaded.
- CT volumes can be reconstructed.
- Required preprocessing can be executed.
- Supported anatomical segmentation can be executed.
- Outputs are stored.
- Results are available for visualization.

## 27.4 MRI Functionality

- Supported MRI studies can be loaded.
- MRI-specific preprocessing can be executed.
- MRI volumes can be reconstructed.
- Compatible segmentation can be executed where available.
- Results can be visualized.

## 27.5 X-ray Functionality

- Supported X-ray images can be uploaded.
- Images can be displayed in the 2D viewer.
- Basic image navigation and viewing operations work.
- Supported AI analysis can be integrated where available.

## 27.6 AI Functionality

- Selected disease-specific AI workflows can be executed.
- Model compatibility is checked.
- Outputs are stored and traceable.
- AI assistant can answer permitted contextual questions.
- AI limitations are communicated appropriately.

## 27.7 Visualization Functionality

- 2D imaging viewer works.
- 3D volumetric visualization works for supported inputs.
- Anatomical models can be displayed where available.
- Users can interact with the visualization.
- Generated outputs remain associated with the original study.

## 27.8 System Quality

- Unauthorized access is prevented.
- Processing errors are handled.
- Processing history is maintained.
- Large processing operations do not block ordinary web requests.
- The frontend is usable and consistent.
- Core workflows can be demonstrated reliably.

---

# 28. Glossary

| Term             | Meaning                                                                          |
|------------------|----------------------------------------------------------------------------------|
| MedSpatial       | AI-assisted medical imaging and spatial anatomy visualization platform           |
| DICOM            | Digital Imaging and Communications in Medicine                                   |
| CT               | Computed Tomography                                                              |
| MRI              | Magnetic Resonance Imaging                                                       |
| X-ray            | Projection-based radiographic imaging                                            |
| Volume           | Three-dimensional representation of imaging data                                 |
| Voxel            | Three-dimensional equivalent of a pixel                                          |
| Segmentation     | Identification of anatomical regions or structures in image data                 |
| Inference        | Execution of a trained AI model on input data                                    |
| Model Registry   | Collection of model metadata and configuration                                   |
| TotalSegmentator | An AI-based anatomical segmentation tool for supported medical imaging workflows |
| VTK              | Visualization Toolkit                                                            |
| vtk.js           | JavaScript implementation of VTK visualization capabilities                      |
| Three.js         | JavaScript library for 3D graphics                                               |
| Volume Rendering | Visualization of three-dimensional image volume data                             |
| Surface Mesh     | Polygonal representation of an anatomical structure                              |
| DFD              | Data Flow Diagram                                                                |
| ERD              | Entity Relationship Diagram                                                      |
| SRS              | Software Requirements Specification                                              |
| UML              | Unified Modeling Language                                                        |
| AI Assistant     | Contextual assistant for permitted imaging and anatomy-related questions         |

---

# 29. Final Architecture Decisions

The following decisions define the intended direction of the complete MVP.

1. MedSpatial remains a focused medical imaging SaaS platform.
2. The existing Django backend is the foundation and must be preserved.
3. The frontend is being enhanced using the Zengnia-inspired dashboard design.
4. CT is the first implemented imaging pipeline and the reference for further pipeline development.
5. MRI processing will use modality-specific preprocessing and compatible models.
6. X-ray support will primarily focus on 2D image workflows.
7. Anatomical segmentation and disease-specific AI are separate capabilities.
8. AI model integration must be modular.
9. AI assistant functionality must enforce normal application permissions.
10. VTK/vtk.js will be considered for medical volume rendering and scientific visualization.
11. Three.js will be considered for interactive 3D scenes and anatomical mesh interaction.
12. The visualization technologies will complement each other where appropriate.
13. Processing jobs must have explicit states and error handling.
14. All generated outputs must be traceable to their original imaging studies.
15. Large imaging files should use suitable file storage.
16. The platform must not claim that AI-assisted outputs are confirmed medical diagnoses.
17. The final SRS must document the complete intended MVP, including capabilities that are still under development.

---

# 30. Guidance for Preparing the Final SRS

This README is the overall technical and functional reference for preparing the SRS.

The SRS should be written using the complete intended MedSpatial MVP rather than describing only the current
implementation.

The team should organize the final SRS approximately as follows:

1. Introduction
    - Purpose
    - Scope
    - Definitions
    - References
    - Document Overview

2. Overall Description
    - Product Perspective
    - Product Functions
    - User Classes
    - Operating Environment
    - Design Constraints
    - Assumptions and Dependencies

3. System Features
    - Authentication
    - Organization Management
    - Doctor Management
    - Patient Management
    - Imaging Study Management
    - CT Processing
    - MRI Processing
    - X-ray Support
    - Anatomical Segmentation
    - Disease-Specific AI
    - 2D Visualization
    - 3D Visualization
    - AI Assistant
    - Processing History
    - Results Management

4. External Interface Requirements
    - User Interface
    - Software Interfaces
    - Hardware Interfaces
    - Communication Interfaces

5. Non-Functional Requirements
    - Security
    - Performance
    - Reliability
    - Usability
    - Scalability
    - Maintainability
    - Compatibility
    - Privacy and Safety

6. System Models
    - Use Case Diagram
    - ER Diagram
    - Class Diagram
    - Sequence Diagrams
    - Activity Diagrams
    - State Diagrams
    - DFDs
    - Component Diagram
    - Deployment Diagram

7. Database Requirements
    - Entity Definitions
    - Relationships
    - Data Constraints
    - File Storage Requirements

8. AI and Imaging Requirements
    - Modality-Specific Pipelines
    - Segmentation
    - Disease-Specific Inference
    - Model Management
    - Visualization
    - AI Assistant

9. Testing and Acceptance Criteria

10. Future Enhancements

**Final note:** This document defines the complete intended MVP architecture and requirements. Before treating any
conceptual entity, field, workflow, or relationship as an implemented feature, compare it with the actual MedSpatial
source code and database models. The SRS should describe what the complete system is intended to do, while the
implementation report should separately describe what has already been completed.
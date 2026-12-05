# MedSpatial Frontend Architecture & Design Guidelines

**Project:** MedSpatial — AI-Assisted 2D-to-3D Medical Imaging and Spatial Anatomy Visualization Platform  
**Frontend architecture:** Django Templates + HTML + CSS + JavaScript + Bootstrap (where already used)  
**Primary UI reference:** Dreams Core — Multi Purpose Admin Template  
**Status:** Frontend redesign foundation

---

## 1. Purpose

MedSpatial is a medical imaging and spatial anatomy visualization platform being developed as a BSCS Final Year Project.

The frontend must communicate the quality and seriousness of a professional medical technology product.

The interface should feel like a modern medical SaaS platform, not a basic student dashboard or a generic admin panel.

The frontend redesign must improve:

- Visual consistency.
- Typography and readability.
- Page structure and spacing.
- Navigation and information hierarchy.
- Forms, tables, cards, and dashboard components.
- Medical imaging workspace usability.
- Responsive behavior across desktop, tablet, and mobile.
- Consistency across all application modules.

The redesign must preserve the existing application's functionality.

**Visual redesign must not break backend functionality.**

---

## 2. Primary UI Reference

### Dreams Core — Multi Purpose Tailwind CSS Admin HTML Template

ThemeForest product:

https://themeforest.net/item/dreams-core-multi-purpose-tailwind-css-admin-html-template/64974775

Live preview:

https://dreamscore.dreamstechnologies.com/tailwind/index.html

Dreams Core is the primary visual reference for the MedSpatial redesign.

Use it as inspiration for:

- Dashboard composition.
- Sidebar navigation.
- Top navigation.
- Page headers.
- Cards and statistics.
- Data tables.
- Form layouts.
- Spacing and alignment.
- Medical and hospital management interfaces.
- Professional SaaS styling.

### Important implementation rule

Dreams Core is a visual and component reference, not a replacement for the MedSpatial application architecture.

Do not blindly copy its complete frontend into this project.

The template uses Tailwind CSS, while MedSpatial uses Django templates and may have existing Bootstrap dependencies.

Therefore:

1. Inspect the downloaded template before extracting assets.
2. Identify which components and assets are actually useful.
3. Reimplement or adapt components to the existing MedSpatial architecture.
4. Avoid loading Tailwind Preflight/global resets alongside Bootstrap without a deliberate compatibility strategy.
5. Do not replace existing Django views, URLs, models, or forms with template-specific functionality.
6. Do not introduce dependencies merely because the reference template uses them.

---

## 3. Core Technology Decisions

The current frontend architecture is based on:

| Layer | Technology |
|---|---|
| Backend rendering | Django Templates |
| Page structure | HTML |
| Styling | Custom CSS |
| Existing UI framework | Bootstrap, where already required |
| Client-side behavior | Vanilla JavaScript |
| 3D visualization | Three.js / vtk.js direction |
| Backend | Existing Django application |
| AI processing | Existing and planned AI platform modules |

Do not introduce React, Next.js, Vue, or Tailwind as a replacement frontend architecture unless the project owner explicitly changes this decision.

The application should remain compatible with Django server-side rendering.

---

## 4. Visual Design Direction

### Overall appearance

The application should use a mature medical technology design language.

The desired appearance is:

- Professional.
- Clean.
- Minimal but not empty.
- Spacious.
- Structured.
- Readable.
- Modern.
- Suitable for a medical imaging platform.

Avoid:

- Childish colors.
- Excessive gradients.
- Excessive rounded corners.
- Tiny typography.
- Too many decorative icons.
- Overloaded dashboards.
- Unnecessary animations.
- Excessive shadows.
- Unnecessary visual elements.
- Generic-looking admin pages.

### Color palette

The initial design system uses:

| Purpose | Color |
|---|---|
| Primary sidebar | `#102A43` |
| Secondary navy | `#163650` |
| Primary teal | `#087E78` |
| Secondary teal | `#0B938B` |
| Accent teal | `#13A69B` |
| Main background | `#F4F7FA` |
| Card background | `#FFFFFF` |
| Main text | `#253746` |
| Secondary text | `#607384` |
| Muted text | `#8293A1` |
| Borders | `#E3EAF0` |
| Success | `#16845B` |
| Warning | `#A96A12` |
| Danger | `#C34242` |

The palette can evolve, but all pages should use shared design tokens rather than introducing unrelated colors.

### Typography

Typography must remain comfortably readable.

Recommended desktop sizes:

| Element | Target size |
|---|---:|
| Main page title | 25–31px |
| Section heading | 18–20px |
| Card title | 16–18px |
| Body text | 15–16px |
| Table content | 14–15px |
| Form labels | 14–15px |
| Supporting text | 12–13px |
| Small metadata | 12px minimum where practical |

Use Inter when available, with a system font fallback.

Do not make the entire interface small simply to fit more information on a screen.

Information density should be controlled through layout and hierarchy, not tiny fonts.

---

## 5. Global Application Layout

The shared application shell is:

`templates/base.html`

The global stylesheet is:

`static/medspatial/css/app.css`

The shared JavaScript is:

`static/medspatial/js/app.js`

### Main layout

The authenticated application should have:

1. A dark navy sidebar.
2. A white topbar.
3. A light gray application canvas.
4. White content cards.
5. A consistent footer.
6. A responsive mobile navigation drawer.

### Sidebar

The sidebar should contain:

- MedSpatial brand.
- Authenticated user information.
- Primary navigation.
- Navigation groups.
- Platform status area.
- Sign-out action.

Only add navigation links when the corresponding Django URL and page actually exist.

Do not create dead navigation links.

### Topbar

The topbar should provide:

- Current page or workspace title.
- Mobile sidebar toggle.
- Page-specific actions.
- Authenticated user information.

### Main content

Every authenticated page should use a consistent content area.

Page structure should normally follow:

1. Breadcrumbs, where useful.
2. Page title.
3. Short page description.
4. Page-level actions.
5. Main content.
6. Supporting sections, if required.

---

## 6. Navigation Architecture

The planned navigation hierarchy is:

### Workspace

- Dashboard
- Organizations
- Doctors
- Patients

### Medical Imaging

- Imaging Studies
- CT Scan Workspace
- X-ray Workspace
- 3D Visualization

### Intelligence

- AI Processing
- Analytics & Reports
- AI Assistant

### Administration

- User Management
- Settings
- Access & Permissions

This is the intended information architecture, not permission to create placeholder routes.

Navigation must reflect the actual implemented application.

Before adding a link:

1. Inspect the relevant Django URL configuration.
2. Confirm the URL name.
3. Confirm the view exists.
4. Confirm the user has permission to access it.
5. Add the navigation item only after those checks.

---

## 7. Django Template Architecture

The base template exposes reusable blocks.

| Block | Purpose |
|---|---|
| `title` | Browser page title |
| `subtitle` | Additional browser title text |
| `css` | Page-specific CSS |
| `extra_head` | Additional head elements |
| `body_class` | Page-specific body class |
| `only-body` | Full-body replacement for special layouts |
| `header` | Main sidebar |
| `primary_navigation` | Primary navigation structure |
| `workspace_navigation` | Additional workspace navigation |
| `medical_imaging_navigation` | Medical imaging navigation |
| `intelligence_navigation` | Intelligence navigation |
| `administration_navigation` | Administration navigation |
| `topbar` | Main topbar |
| `topbar_title` | Current workspace title |
| `topbar_actions` | Page-specific topbar actions |
| `breadcrumbs` | Breadcrumb navigation |
| `page_header` | Page title and actions |
| `content` | Main page content |
| `footer` | Application footer |
| `js` | Page-specific JavaScript files |
| `js-code` | Inline page-specific JavaScript |

### Important Django block behavior

When a child template overrides a block, Django replaces the parent block's contents.

If the child needs to retain the parent content, use:

`{{ block.super }}`

For example:

```django
{% block js %}
    {{ block.super }}
    <script src="{% static 'medspatial/js/my-page.js' %}"></script>
{% endblock %}
```

Do not remove or rename the `only-body` block without checking the authentication templates.

Some account pages may intentionally provide their own full-body layout.

### Example authenticated page

Use this structure as a starting point:

```django
{% extends "base.html" %}

{% block title %}Organizations | MedSpatial{% endblock %}

{% block topbar_title %}
    Organizations
{% endblock %}

{% block breadcrumbs %}
<div class="ms-breadcrumbs">
    <a href="{% url 'organizations:organization_list' %}">
        Workspace
    </a>
    <span class="ms-breadcrumb-separator">/</span>
    <span>Organizations</span>
</div>
{% endblock %}

{% block page_header %}
<section class="ms-page-header">
    <div class="ms-page-header-content">
        <h2 class="ms-page-title">Organizations</h2>
        <p class="ms-page-description">
            Manage organizations and their associated information.
        </p>
    </div>

    <div class="ms-page-actions">
        <!-- Add only real, working page actions here. -->
    </div>
</section>
{% endblock %}

{% block content %}
<section class="ms-card">
    <div class="ms-card-header">
        <h3 class="ms-card-title">Organization List</h3>
    </div>

    <div class="ms-card-body">
        <!-- Preserve the existing page's data and functionality. -->
    </div>
</section>
{% endblock %}
```

This is a structural example. Existing pages must retain their real context variables, forms, actions, and permissions.

---

## 8. CSS Naming Convention

All new global design-system classes should use the `ms-` prefix.

Examples:

- `ms-layout`
- `ms-sidebar`
- `ms-topbar`
- `ms-main`
- `ms-page-header`
- `ms-page-title`
- `ms-card`
- `ms-card-header`
- `ms-card-body`
- `ms-btn`
- `ms-btn-primary`
- `ms-form-control`
- `ms-table`
- `ms-badge`
- `ms-alert`

This prevents unnecessary conflicts with Bootstrap and existing page styles.

### CSS rules

1. Keep global design tokens in `:root`.
2. Keep global layout and reusable components in `app.css`.
3. Put page-specific styling in a dedicated page stylesheet when it becomes substantial.
4. Avoid repeating global component styles in every page.
5. Avoid broad selectors that unexpectedly change existing Bootstrap components.
6. Avoid inline styles except for genuinely dynamic values.
7. Use responsive layouts.
8. Keep styles readable and organized into sections.

Do not add a second global CSS framework without reviewing its reset and compatibility effects.

---

## 9. JavaScript Rules

The shared JavaScript file is:

`static/medspatial/js/app.js`

It is responsible for small global interactions, such as:

- Mobile sidebar behavior.
- Closing navigation with Escape.
- Dismissing Django messages.

Page-specific JavaScript should be placed in separate files when appropriate.

Examples of future page-specific scripts:

- Organization page interactions.
- Patient form interactions.
- Imaging study upload interactions.
- CT visualization controls.
- 3D viewer interactions.

### JavaScript requirements

- Use vanilla JavaScript unless a dependency is justified.
- Avoid unnecessary global variables.
- Avoid duplicating shared behavior.
- Do not put business logic in the frontend when it belongs in Django.
- Preserve existing form submissions and CSRF behavior.
- Ensure interactive controls have real functionality.
- Avoid adding decorative buttons that do nothing.

---

## 10. Medical Imaging Workspace Design

The medical imaging workspace is a core part of MedSpatial and should receive special design attention.

It should not look like a normal CRUD page.

### Imaging workspace priorities

The imaging interface should provide:

- Study information.
- Patient context.
- Imaging modality.
- Scan metadata.
- Processing status.
- Image preview.
- Viewer controls.
- Visualization controls.
- Processing results.
- Relevant technical information.

### CT workspace

The initial implementation focuses on general CT scan volumetric rendering.

The interface should be designed around:

- CT study selection.
- DICOM or supported image input.
- Study metadata.
- Slice viewing.
- Window and level controls where implemented.
- Volume rendering.
- 3D visualization.
- Processing status.
- Relevant anatomical visualization results.

The UI must reflect actual implementation capabilities.

Do not display controls that imply functionality that does not exist.

### X-ray workspace

X-ray is a secondary modality.

Keep the interface consistent with the CT workspace, but adapt its layout and controls to the actual X-ray workflow.

### Medical responsibility

MedSpatial is an educational and visualization platform.

Do not present AI output as a confirmed medical diagnosis.

Use appropriate terminology such as:

- Visualization result.
- AI-assisted analysis.
- Processing result.
- Anatomical segmentation.
- Model-generated observation.

Do not imply clinical certainty unless the project later establishes a properly validated clinical workflow.

---

## 11. Dashboard Design Guidelines

The dashboard should communicate the state of the platform clearly.

Possible dashboard components include:

- Organization statistics.
- Doctor statistics.
- Patient statistics.
- Imaging study statistics.
- CT processing activity.
- Recent imaging studies.
- Recent platform activity.
- Processing status summaries.

Only show statistics that are supported by real backend data.

Do not use fabricated numbers simply to make the dashboard look populated.

Dashboard cards should prioritize useful information rather than decoration.

---

## 12. Forms and Data Tables

### Forms

Forms should:

- Use readable labels.
- Have sufficient spacing.
- Display validation errors clearly.
- Preserve Django form validation.
- Preserve CSRF tokens.
- Support keyboard navigation.
- Group related fields logically.

Do not replace existing Django form fields with hardcoded HTML inputs unless there is a clear reason and backend handling remains correct.

### Tables

Tables should:

- Use clear column headings.
- Have readable row spacing.
- Support horizontal scrolling on smaller screens.
- Distinguish primary information from supporting metadata.
- Provide clear action areas.
- Display empty states where appropriate.

Do not squeeze tables into unreadable layouts.

---

## 13. Responsive Design

The frontend must support:

- Desktop.
- Laptop.
- Tablet.
- Mobile.

Desktop is the primary environment for medical imaging and administrative workflows.

Mobile should remain usable for general application navigation and appropriate data-management tasks.

Responsive behavior should include:

- Collapsible sidebar.
- Mobile-friendly topbar.
- Flexible page headers.
- Wrapping page actions.
- Scrollable tables.
- Appropriate card stacking.
- No horizontal overflow from the main layout.

Do not assume that every complex 3D visualization workflow must be fully supported on a small mobile screen.

---

## 14. Existing Backend and Business Logic Must Be Preserved

This is one of the most important rules in the project.

During UI redesign, preserve:

- Django models.
- Database relationships.
- Views.
- URL names.
- URL namespaces.
- Forms.
- Form validation.
- Context variables.
- Querysets.
- Authentication.
- Permissions.
- Organization relationships.
- User roles.
- File upload behavior.
- CSRF protection.
- Existing JavaScript dependencies.
- Existing business workflows.

Do not rename context variables simply to make a new template easier to write.

Do not invent URL names.

Do not remove backend functionality because it is not immediately visible in the redesigned interface.

If a template requires a change to a view or form, explain the reason and make the smallest necessary change.

---

## 15. Required Page Redesign Workflow

Redesign the application incrementally.

Do not redesign every page simultaneously.

Recommended sequence:

### Phase 1 — Foundation

- [x] Establish the global design direction.
- [x] Create the shared base template.
- [x] Create the global CSS design system.
- [x] Establish the responsive sidebar and topbar.
- [x] Document frontend architecture.

### Phase 2 — Existing application pages

For each existing page:

1. Inspect the current Django template.
2. Inspect its parent template.
3. Inspect its corresponding view.
4. Identify context variables.
5. Identify URL dependencies.
6. Identify forms and JavaScript dependencies.
7. Redesign the visual layout.
8. Preserve all existing functionality.
9. Test the page.
10. Review desktop and mobile layouts.

### Phase 3 — Imaging interfaces

- CT imaging workspace.
- Imaging study details.
- Image viewing.
- 3D visualization.
- X-ray workspace.

### Phase 4 — Intelligence interfaces

- AI processing.
- Processing history.
- Analytics and reports.
- AI assistant interface when implemented.

### Phase 5 — Final consistency review

- Typography.
- Spacing.
- Colors.
- Navigation.
- Forms.
- Tables.
- Responsive behavior.
- Empty states.
- Error states.
- Loading states.
- Accessibility.

---

## 16. Testing Checklist

Before committing a redesigned page, verify:

### Django functionality

- [ ] The page loads without a template error.
- [ ] Existing URL names still work.
- [ ] Context variables are preserved.
- [ ] Forms submit correctly.
- [ ] CSRF protection works.
- [ ] Validation errors appear correctly.
- [ ] Permissions remain enforced.
- [ ] Existing actions still work.
- [ ] Authentication behavior is unchanged.

### UI

- [ ] Page title is readable.
- [ ] Typography is consistent.
- [ ] Spacing is consistent.
- [ ] Sidebar navigation works.
- [ ] Topbar layout works.
- [ ] Cards have consistent styling.
- [ ] Tables remain readable.
- [ ] Forms are properly spaced.
- [ ] Buttons have clear purposes.
- [ ] No dead links or decorative non-functional actions exist.

### Responsive behavior

- [ ] Desktop layout works.
- [ ] Sidebar collapses on smaller screens.
- [ ] Mobile navigation opens and closes.
- [ ] Escape closes the navigation drawer.
- [ ] Tables can scroll horizontally.
- [ ] Page actions wrap correctly.
- [ ] No unintended horizontal overflow exists.

---

## 17. Development Rules for Future Contributors and AI Assistants

Any future contributor or AI assistant working on the MedSpatial frontend must follow these rules:

1. Read this document before making frontend changes.
2. Inspect the current implementation before editing files.
3. Do not assume that a URL, view, model, or feature exists.
4. Do not invent backend functionality.
5. Preserve existing business logic.
6. Use the shared design system.
7. Use the `ms-` prefix for new global UI classes.
8. Maintain readable typography.
9. Avoid childish or overly decorative UI.
10. Prefer professional medical SaaS design.
11. Work incrementally, one page at a time.
12. Provide complete updated files when requested.
13. Explain any required changes outside the frontend.
14. Test the affected page after every meaningful redesign.
15. Do not remove existing functionality simply to simplify the interface.

### File-editing discipline

Before changing a file:

- Read its current contents.
- Understand how it is used.
- Identify its dependencies.
- Check which other templates extend it.
- Preserve required blocks and integrations.

After changing a file:

- Review the complete file.
- Check Django template syntax.
- Check static file paths.
- Check JavaScript dependencies.
- Test the affected page.

---

## 18. Current Frontend File Structure

The expected structure for the new shared frontend foundation is:

```text
project-root/
│
├── templates/
│   ├── base.html
│   └── ...
│
├── static/
│   └── medspatial/
│       ├── css/
│       │   └── app.css
│       │
│       ├── js/
│       │   └── app.js
│       │
│       ├── images/
│       └── ...
│
├── src/
│   └── services/
│       ├── organizations/
│       ├── doctors/
│       ├── patients/
│       └── ai_platform/
│
└── README-frontend.md
```

This is the intended frontend organization. Adapt it to the actual repository structure rather than moving existing application files unnecessarily.

---

## 19. Final Design Principle

MedSpatial should look and behave like a serious medical imaging and spatial visualization product.

The objective is not to make every page visually complicated.

The objective is to make every page:

- Clear.
- Readable.
- Consistent.
- Professional.
- Easy to navigate.
- Appropriate for its medical or administrative purpose.

The Dreams Core template provides the visual reference. The MedSpatial backend and existing business workflows remain the source of truth.

**Design the interface around the real application, not the other way around.**
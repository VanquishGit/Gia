# UI Component Library

<cite>
**Referenced Files in This Document**
- [accordion.tsx](file://GiantsEye/components/ui/accordion.tsx)
- [badge.tsx](file://GiantsEye/components/ui/badge.tsx)
- [button-group.tsx](file://GiantsEye/components/ui/button-group.tsx)
- [button.tsx](file://GiantsEye/components/ui/button.tsx)
- [card.tsx](file://GiantsEye/components/ui/card.tsx)
- [checkbox.tsx](file://GiantsEye/components/ui/checkbox.tsx)
- [collapsible.tsx](file://GiantsEye/components/ui/collapsible.tsx)
- [combobox.tsx](file://GiantsEye/components/ui/combobox.tsx)
- [dialog.tsx](file://GiantsEye/components/ui/dialog.tsx)
- [dropdown-menu.tsx](file://GiantsEye/components/ui/dropdown-menu.tsx)
- [field.tsx](file://GiantsEye/components/ui/field.tsx)
- [file-upload.tsx](file://GiantsEye/components/ui/file-upload.tsx)
- [input-group.tsx](file://GiantsEye/components/ui/input-group.tsx)
- [input.tsx](file://GiantsEye/components/ui/input.tsx)
- [label.tsx](file://GiantsEye/components/ui/label.tsx)
- [menubar.tsx](file://GiantsEye/components/ui/menubar.tsx)
- [multi-step-loader.tsx](file://GiantsEye/components/ui/multi-step-loader.tsx)
- [pagination.tsx](file://GiantsEye/components/ui/pagination.tsx)
- [popover.tsx](file://GiantsEye/components/ui/popover.tsx)
- [select.tsx](file://GiantsEye/components/ui/select.tsx)
- [separator.tsx](file://GiantsEye/components/ui/separator.tsx)
- [sheet.tsx](file://GiantsEye/components/ui/sheet.tsx)
- [sidebar.tsx](file://GiantsEye/components/ui/sidebar.tsx)
- [skeleton.tsx](file://GiantsEye/components/ui/skeleton.tsx)
- [slider.tsx](file://GiantsEye/components/ui/slider.tsx)
- [switch.tsx](file://GiantsEye/components/ui/switch.tsx)
- [textarea.tsx](file://GiantsEye/components/ui/textarea.tsx)
- [toggle.tsx](file://GiantsEye/components/ui/toggle.tsx)
- [tooltip.tsx](file://GiantsEye/components/ui/tooltip.tsx)
- [theme-provider.tsx](file://GiantsEye/components/theme-provider.tsx)
- [theme-toggle.tsx](file://GiantsEye/components/theme-toggle.tsx)
- [globals.css](file://GiantsEye/app/globals.css)
- [package.json](file://GiantsEye/package.json)
- [components.json](file://GiantsEye/components.json)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [use-mobile.ts](file://GiantsEye/hooks/use-mobile.ts)
- [PortfolioBuilder.tsx](file://GiantsEye/app/portfolio/PortfolioBuilder.tsx)
</cite>

## Table of Contents
1. [Introduction](#introduction)
2. [Project Structure](#project-structure)
3. [Core Components](#core-components)
4. [Architecture Overview](#architecture-overview)
5. [Detailed Component Analysis](#detailed-component-analysis)
6. [Dependency Analysis](#dependency-analysis)
7. [Performance Considerations](#performance-considerations)
8. [Troubleshooting Guide](#troubleshooting-guide)
9. [Conclusion](#conclusion)
10. [Appendices](#appendices)

## Introduction
This document describes the UI component library used in the frontend application. It explains the component architecture, design system integration via Tailwind CSS and Radix UI, reusable component patterns, and practical guidance for composition, accessibility, responsiveness, and state management. The library includes foundational controls (buttons, inputs, toggles), composite widgets (dialogs, sheets, dropdowns), layout primitives (cards, separators), and interactive utilities (tooltips, popovers, accordions).

## Project Structure
The UI components live under the components/ui directory and are consumed by pages and shared layouts. Styling is centralized in the global stylesheet and configured via a components manifest. Theme support is provided by a theme provider and toggle.

```mermaid
graph TB
subgraph "App Layer"
Pages["Pages and Layouts"]
end
subgraph "Components Library"
UI["components/ui/*"]
Theme["Theme Provider/Toggle"]
end
subgraph "Styling"
CSS["globals.css"]
Manifest["components.json"]
end
Pages --> UI
UI --> CSS
UI --> Manifest
Theme --> UI
```

**Diagram sources**
- [globals.css](file://GiantsEye/app/globals.css)
- [components.json](file://GiantsEye/components.json)
- [theme-provider.tsx](file://GiantsEye/components/theme-provider.tsx)
- [theme-toggle.tsx](file://GiantsEye/components/theme-toggle.tsx)

**Section sources**
- [globals.css](file://GiantsEye/app/globals.css)
- [components.json](file://GiantsEye/components.json)
- [theme-provider.tsx](file://GiantsEye/components/theme-provider.tsx)
- [theme-toggle.tsx](file://GiantsEye/components/theme-toggle.tsx)

## Core Components
This section outlines the primary categories of components and their roles:
- Foundations: Button, Input, Textarea, Select, Checkbox, Switch, Slider, Toggle
- Composite Controls: Dialog, Sheet, Dropdown Menu, Popover, Tooltip, Menubar, Accordion
- Layout and Presentation: Card, Badge, Separator, Skeleton
- Form Utilities: Field, Label, File Upload, Multi-step Loader, Pagination
- Navigation and Sidebar: Sidebar, Collapsible
- Grouping and Composition: Button Group, Input Group

These components are built with composability and accessibility in mind, leveraging Radix UI primitives for robust semantics and Tailwind CSS for styling.

**Section sources**
- [button.tsx](file://GiantsEye/components/ui/button.tsx)
- [input.tsx](file://GiantsEye/components/ui/input.tsx)
- [textarea.tsx](file://GiantsEye/components/ui/textarea.tsx)
- [select.tsx](file://GiantsEye/components/ui/select.tsx)
- [checkbox.tsx](file://GiantsEye/components/ui/checkbox.tsx)
- [switch.tsx](file://GiantsEye/components/ui/switch.tsx)
- [slider.tsx](file://GiantsEye/components/ui/slider.tsx)
- [toggle.tsx](file://GiantsEye/components/ui/toggle.tsx)
- [dialog.tsx](file://GiantsEye/components/ui/dialog.tsx)
- [sheet.tsx](file://GiantsEye/components/ui/sheet.tsx)
- [dropdown-menu.tsx](file://GiantsEye/components/ui/dropdown-menu.tsx)
- [popover.tsx](file://GiantsEye/components/ui/popover.tsx)
- [tooltip.tsx](file://GiantsEye/components/ui/tooltip.tsx)
- [menubar.tsx](file://GiantsEye/components/ui/menubar.tsx)
- [accordion.tsx](file://GiantsEye/components/ui/accordion.tsx)
- [card.tsx](file://GiantsEye/components/ui/card.tsx)
- [badge.tsx](file://GiantsEye/components/ui/badge.tsx)
- [separator.tsx](file://GiantsEye/components/ui/separator.tsx)
- [skeleton.tsx](file://GiantsEye/components/ui/skeleton.tsx)
- [field.tsx](file://GiantsEye/components/ui/field.tsx)
- [label.tsx](file://GiantsEye/components/ui/label.tsx)
- [file-upload.tsx](file://GiantsEye/components/ui/file-upload.tsx)
- [multi-step-loader.tsx](file://GiantsEye/components/ui/multi-step-loader.tsx)
- [pagination.tsx](file://GiantsEye/components/ui/pagination.tsx)
- [sidebar.tsx](file://GiantsEye/components/ui/sidebar.tsx)
- [collapsible.tsx](file://GiantsEye/components/ui/collapsible.tsx)
- [button-group.tsx](file://GiantsEye/components/ui/button-group.tsx)
- [input-group.tsx](file://GiantsEye/components/ui/input-group.tsx)

## Architecture Overview
The component library follows a layered architecture:
- Base primitives: styled with Tailwind classes and composed via Radix UI’s headless primitives.
- Composite components: higher-order wrappers around primitives that expose accessible APIs and consistent styling.
- Shared utilities: theme provider, mobile detection hook, and context providers for stateful behaviors.

```mermaid
graph TB
subgraph "Base Primitives"
RP["Radix UI Primitives"]
TW["Tailwind Classes"]
end
subgraph "Composite Components"
CButton["Button"]
CDialog["Dialog"]
CSelect["Select"]
CCheckbox["Checkbox"]
CField["Field"]
CAccord["Accordion"]
CCard["Card"]
end
subgraph "Utilities"
TP["Theme Provider"]
UM["use-mobile Hook"]
FC["FilterContext"]
end
RP --> CButton
RP --> CDialog
RP --> CSelect
RP --> CCheckbox
RP --> CField
RP --> CAccord
RP --> CCard
TW --> CButton
TW --> CDialog
TW --> CSelect
TW --> CCheckbox
TW --> CField
TW --> CAccord
TW --> CCard
TP --> CButton
TP --> CDialog
TP --> CSelect
TP --> CCheckbox
TP --> CField
TP --> CAccord
TP --> CCard
UM --> CDialog
UM --> CSelect
FC --> CField
```

**Diagram sources**
- [button.tsx](file://GiantsEye/components/ui/button.tsx)
- [dialog.tsx](file://GiantsEye/components/ui/dialog.tsx)
- [select.tsx](file://GiantsEye/components/ui/select.tsx)
- [checkbox.tsx](file://GiantsEye/components/ui/checkbox.tsx)
- [field.tsx](file://GiantsEye/components/ui/field.tsx)
- [accordion.tsx](file://GiantsEye/components/ui/accordion.tsx)
- [card.tsx](file://GiantsEye/components/ui/card.tsx)
- [theme-provider.tsx](file://GiantsEye/components/theme-provider.tsx)
- [use-mobile.ts](file://GiantsEye/hooks/use-mobile.ts)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)

## Detailed Component Analysis

### Buttons
- Purpose: Trigger actions with consistent sizing, variants, and states.
- Props and customization: Variant, size, disabled state, loading indicator, icon slots, and className overrides.
- Accessibility: Inherits focus management and keyboard interactions from the base primitive.
- Composition: Can be grouped into ButtonGroup for related actions.

```mermaid
classDiagram
class Button {
+variant
+size
+disabled
+loading
+className
+onClick()
}
class ButtonGroup {
+children
+orientation
+className
}
ButtonGroup --> Button : "contains"
```

**Diagram sources**
- [button.tsx](file://GiantsEye/components/ui/button.tsx)
- [button-group.tsx](file://GiantsEye/components/ui/button-group.tsx)

**Section sources**
- [button.tsx](file://GiantsEye/components/ui/button.tsx)
- [button-group.tsx](file://GiantsEye/components/ui/button-group.tsx)

### Inputs and Forms
- Input: Single-line text input with validation and placeholder support.
- Textarea: Multi-line text area with resize behavior.
- Select: Single and multi-select with searchable option set.
- Combobox: Open/close behavior with filtered suggestions.
- Checkbox: Two-state selection with indeterminate support.
- Switch: On/off toggle with accessible labeling.
- Slider: Range selection with discrete steps.
- Toggle: Persistent on/off selection.
- Field and Label: Semantic grouping and labeling for form controls.
- File Upload: Drag-and-drop and file selection with previews.
- Pagination: Numeric navigation with ellipsis and current page highlighting.

```mermaid
classDiagram
class Input {
+value
+onChange()
+placeholder
+disabled
+error
+className
}
class Textarea {
+value
+onChange()
+placeholder
+disabled
+rows
+className
}
class Select {
+value
+onValueChange()
+options
+placeholder
+disabled
+className
}
class Combobox {
+value
+onValueChange()
+searchTerm
+onSearchChange()
+options
+className
}
class Checkbox {
+checked
+onCheckedChange()
+indeterminate
+disabled
+className
}
class Switch {
+checked
+onCheckedChange()
+disabled
+className
}
class Slider {
+value
+onValueChange()
+min
+max
+step
+className
}
class Toggle {
+pressed
+onPressedChange()
+disabled
+className
}
class Field {
+label
+hint
+error
+children
+className
}
class Label {
+text
+required
+className
}
class FileUpload {
+onFilesSelected()
+accept
+multiple
+className
}
class Pagination {
+currentPage
+totalPages
+onPageChange()
+className
}
```

**Diagram sources**
- [input.tsx](file://GiantsEye/components/ui/input.tsx)
- [textarea.tsx](file://GiantsEye/components/ui/textarea.tsx)
- [select.tsx](file://GiantsEye/components/ui/select.tsx)
- [combobox.tsx](file://GiantsEye/components/ui/combobox.tsx)
- [checkbox.tsx](file://GiantsEye/components/ui/checkbox.tsx)
- [switch.tsx](file://GiantsEye/components/ui/switch.tsx)
- [slider.tsx](file://GiantsEye/components/ui/slider.tsx)
- [toggle.tsx](file://GiantsEye/components/ui/toggle.tsx)
- [field.tsx](file://GiantsEye/components/ui/field.tsx)
- [label.tsx](file://GiantsEye/components/ui/label.tsx)
- [file-upload.tsx](file://GiantsEye/components/ui/file-upload.tsx)
- [pagination.tsx](file://GiantsEye/components/ui/pagination.tsx)

**Section sources**
- [input.tsx](file://GiantsEye/components/ui/input.tsx)
- [textarea.tsx](file://GiantsEye/components/ui/textarea.tsx)
- [select.tsx](file://GiantsEye/components/ui/select.tsx)
- [combobox.tsx](file://GiantsEye/components/ui/combobox.tsx)
- [checkbox.tsx](file://GiantsEye/components/ui/checkbox.tsx)
- [switch.tsx](file://GiantsEye/components/ui/switch.tsx)
- [slider.tsx](file://GiantsEye/components/ui/slider.tsx)
- [toggle.tsx](file://GiantsEye/components/ui/toggle.tsx)
- [field.tsx](file://GiantsEye/components/ui/field.tsx)
- [label.tsx](file://GiantsEye/components/ui/label.tsx)
- [file-upload.tsx](file://GiantsEye/components/ui/file-upload.tsx)
- [pagination.tsx](file://GiantsEye/components/ui/pagination.tsx)

### Dialogs and Sheets
- Dialog: Modal overlay with focus trapping and escape-to-close behavior.
- Sheet: Slide-in panel from an edge with backdrop and scroll containment.
- Popover: Floating overlay anchored to a trigger element.
- Dropdown Menu: Triggered menu with keyboard navigation and selection.
- Menubar: Horizontal menu bar with nested items and mnemonics.

```mermaid
sequenceDiagram
participant U as "User"
participant T as "Trigger"
participant D as "Dialog"
participant B as "Backdrop"
U->>T : Click
T->>D : Open
D->>B : Render backdrop
D->>D : Focus trap
U->>D : Press Escape
D->>D : Close
D->>B : Remove backdrop
```

**Diagram sources**
- [dialog.tsx](file://GiantsEye/components/ui/dialog.tsx)
- [popover.tsx](file://GiantsEye/components/ui/popover.tsx)
- [dropdown-menu.tsx](file://GiantsEye/components/ui/dropdown-menu.tsx)
- [menubar.tsx](file://GiantsEye/components/ui/menubar.tsx)
- [sheet.tsx](file://GiantsEye/components/ui/sheet.tsx)

**Section sources**
- [dialog.tsx](file://GiantsEye/components/ui/dialog.tsx)
- [sheet.tsx](file://GiantsEye/components/ui/sheet.tsx)
- [popover.tsx](file://GiantsEye/components/ui/popover.tsx)
- [dropdown-menu.tsx](file://GiantsEye/components/ui/dropdown-menu.tsx)
- [menubar.tsx](file://GiantsEye/components/ui/menubar.tsx)

### Accordions and Collapsible
- Accordion: Stackable panels with single or multiple expanded states.
- Collapsible: Simple expand/collapse with controlled open state.

```mermaid
flowchart TD
Start(["Open/Close Action"]) --> CheckState{"Is item expanded?"}
CheckState --> |Yes| Collapse["Set open=false"]
CheckState --> |No| Expand["Set open=true"]
Collapse --> Update["Re-render children"]
Expand --> Update
Update --> End(["Done"])
```

**Diagram sources**
- [accordion.tsx](file://GiantsEye/components/ui/accordion.tsx)
- [collapsible.tsx](file://GiantsEye/components/ui/collapsible.tsx)

**Section sources**
- [accordion.tsx](file://GiantsEye/components/ui/accordion.tsx)
- [collapsible.tsx](file://GiantsEye/components/ui/collapsible.tsx)

### Cards and Layout Primitives
- Card: Container with optional header, footer, and elevation.
- Badge: Small status or count indicator.
- Separator: Divider for grouping content.
- Skeleton: Loading placeholder with animated shimmer.

```mermaid
classDiagram
class Card {
+header
+footer
+elevation
+className
}
class Badge {
+content
+variant
+className
}
class Separator {
+orientation
+className
}
class Skeleton {
+width
+height
+className
}
```

**Diagram sources**
- [card.tsx](file://GiantsEye/components/ui/card.tsx)
- [badge.tsx](file://GiantsEye/components/ui/badge.tsx)
- [separator.tsx](file://GiantsEye/components/ui/separator.tsx)
- [skeleton.tsx](file://GiantsEye/components/ui/skeleton.tsx)

**Section sources**
- [card.tsx](file://GiantsEye/components/ui/card.tsx)
- [badge.tsx](file://GiantsEye/components/ui/badge.tsx)
- [separator.tsx](file://GiantsEye/components/ui/separator.tsx)
- [skeleton.tsx](file://GiantsEye/components/ui/skeleton.tsx)

### Navigation and Sidebar
- Sidebar: Collapsible navigation container with branding and items.
- Collapsible: Reusable primitive for sidebar items.

```mermaid
classDiagram
class Sidebar {
+brand
+items
+collapsible
+className
}
class Collapsible {
+open
+onOpenChange()
+className
}
Sidebar --> Collapsible : "uses"
```

**Diagram sources**
- [sidebar.tsx](file://GiantsEye/components/ui/sidebar.tsx)
- [collapsible.tsx](file://GiantsEye/components/ui/collapsible.tsx)

**Section sources**
- [sidebar.tsx](file://GiantsEye/components/ui/sidebar.tsx)
- [collapsible.tsx](file://GiantsEye/components/ui/collapsible.tsx)

### Tooltips and Popovers
- Tooltip: Short help text revealed on hover/focus.
- Popover: Floating panel with anchor positioning and focus management.

```mermaid
sequenceDiagram
participant U as "User"
participant T as "Trigger"
participant P as "Popover"
U->>T : Hover/Focus
T->>P : Show
U->>P : Move pointer away
P->>T : Hide
```

**Diagram sources**
- [tooltip.tsx](file://GiantsEye/components/ui/tooltip.tsx)
- [popover.tsx](file://GiantsEye/components/ui/popover.tsx)

**Section sources**
- [tooltip.tsx](file://GiantsEye/components/ui/tooltip.tsx)
- [popover.tsx](file://GiantsEye/components/ui/popover.tsx)

## Dependency Analysis
The component library integrates with external dependencies and internal utilities:
- Radix UI: Provides accessible, unstyled primitives for composite components.
- Tailwind CSS: Utility-first styling applied consistently across components.
- Theme Provider: Centralized theme switching and persistence.
- Mobile Detection Hook: Responsive behavior for small screens.
- Filter Context: Shared filtering state for portfolio-related components.

```mermaid
graph LR
R["Radix UI"] --> C["Components"]
TW["Tailwind CSS"] --> C
TP["Theme Provider"] --> C
UM["use-mobile Hook"] --> C
FC["FilterContext"] --> C
C --> App["App Pages"]
```

**Diagram sources**
- [button.tsx](file://GiantsEye/components/ui/button.tsx)
- [dialog.tsx](file://GiantsEye/components/ui/dialog.tsx)
- [select.tsx](file://GiantsEye/components/ui/select.tsx)
- [theme-provider.tsx](file://GiantsEye/components/theme-provider.tsx)
- [use-mobile.ts](file://GiantsEye/hooks/use-mobile.ts)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)

**Section sources**
- [package.json](file://GiantsEye/package.json)
- [theme-provider.tsx](file://GiantsEye/components/theme-provider.tsx)
- [use-mobile.ts](file://GiantsEye/hooks/use-mobile.ts)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)

## Performance Considerations
- Prefer lightweight primitives and avoid unnecessary re-renders by lifting state to appropriate scopes.
- Use virtualization for long lists inside menus or comboboxes.
- Defer heavy computations in tooltips/popovers until they are visible.
- Minimize className churn by composing styles rather than toggling many classes per render.
- Leverage the theme provider to batch style updates and reduce repaints during theme switches.

## Troubleshooting Guide
- Focus trapping and Escape behavior: Ensure dialogs and sheets are properly closed on Escape and that focus returns to the trigger.
- Keyboard navigation: Verify that menus and accordions support arrow keys and Enter/Space activation.
- Responsive behavior: Confirm that mobile-specific components adapt to viewport width using the mobile detection hook.
- Styling conflicts: Check Tailwind ordering and ensure global styles do not override component classes unintentionally.
- Context state: Validate that shared state (e.g., filters) is initialized and updated consistently across components.

**Section sources**
- [dialog.tsx](file://GiantsEye/components/ui/dialog.tsx)
- [accordion.tsx](file://GiantsEye/components/ui/accordion.tsx)
- [use-mobile.ts](file://GiantsEye/hooks/use-mobile.ts)
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)

## Conclusion
The UI component library provides a cohesive, accessible, and customizable foundation for building interfaces. By combining Radix UI primitives with Tailwind CSS and shared utilities, components remain consistent, maintainable, and extensible. Developers can compose reliable experiences while advanced users can customize appearance and behavior through documented props and styling hooks.

## Appendices

### Design System and Styling Patterns
- Tailwind CSS: Utility classes are applied consistently across components for spacing, color, typography, and layout.
- Global Styles: Centralized in the global stylesheet to ensure consistent resets and base styles.
- Components Manifest: Defines component metadata and aliases for consistent integration.

**Section sources**
- [globals.css](file://GiantsEye/app/globals.css)
- [components.json](file://GiantsEye/components.json)

### Accessibility Compliance
- Roles and ARIA: Components expose accessible roles and attributes via Radix UI.
- Keyboard Navigation: Full keyboard support for menus, dialogs, and interactive controls.
- Focus Management: Proper focus trapping and return to triggers after interaction.
- Screen Reader Support: Labels, hints, and error messaging are surfaced to assistive technologies.

**Section sources**
- [dialog.tsx](file://GiantsEye/components/ui/dialog.tsx)
- [dropdown-menu.tsx](file://GiantsEye/components/ui/dropdown-menu.tsx)
- [accordion.tsx](file://GiantsEye/components/ui/accordion.tsx)
- [field.tsx](file://GiantsEye/components/ui/field.tsx)

### Responsive Design Guidelines
- Breakpoints: Use Tailwind’s responsive modifiers to adapt layouts for mobile and desktop.
- Touch Targets: Ensure interactive elements meet minimum touch target sizes.
- Overlay Behavior: Adjust dialogs and sheets to stack vertically on small screens.
- Typography: Scale text appropriately across devices using utility classes.

**Section sources**
- [use-mobile.ts](file://GiantsEye/hooks/use-mobile.ts)
- [globals.css](file://GiantsEye/app/globals.css)

### Component Composition Examples
- Button Group: Combine multiple actions with consistent spacing and alignment.
- Input Group: Pair inputs with icons, labels, or buttons for enhanced UX.
- Field Wrappers: Encapsulate labels, hints, and errors for form controls.
- Sidebar Navigation: Compose collapsible items with icons and labels.

**Section sources**
- [button-group.tsx](file://GiantsEye/components/ui/button-group.tsx)
- [input-group.tsx](file://GiantsEye/components/ui/input-group.tsx)
- [field.tsx](file://GiantsEye/components/ui/field.tsx)
- [sidebar.tsx](file://GiantsEye/components/ui/sidebar.tsx)

### State Management Patterns
- Local State: Keep ephemeral UI state within components (e.g., open/closed, selected value).
- Shared State: Use context providers for cross-component state (e.g., filters).
- Controlled vs Uncontrolled: Expose both controlled and uncontrolled modes where appropriate.

**Section sources**
- [FilterContext.tsx](file://GiantsEye/contexts/FilterContext.tsx)
- [dialog.tsx](file://GiantsEye/components/ui/dialog.tsx)
- [select.tsx](file://GiantsEye/components/ui/select.tsx)
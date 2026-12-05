# Inventra UI/UX and Brand Guide

## Brand

- Product: Inventra
- Tagline: Smarter Inventory. Better Business.
- Direction: Forest
- Platform: Windows desktop
- Desktop framework: PySide6
- Mobile viewing: React/TypeScript PWA

The interface is clean and professional. It avoids decorative gradients, glowing effects, and
excessive shadows.

## Forest tokens

| Token | Hex |
|---|---|
| Forest 900 | `#173B32` |
| Forest 800 | `#1F4A3D` |
| Forest 700 | `#28634F` |
| Forest 100 | `#E5F0E9` |
| Mint 100 | `#DDF3E8` |
| Warm background | `#F7F8F5` |
| Surface | `#FFFFFF` |
| Primary text | `#1D2924` |
| Secondary text | `#66736C` |
| Border | `#E1E7E2` |
| Success | `#247A50` |
| Warning | `#A96B16` |
| Danger | `#B64242` |
| Information | `#356B9A` |

Theme values are centralized in `inventra/presentation/theme.py`. Components must use these
tokens instead of introducing local color literals.

## Typography

Segoe UI is the practical fallback on Windows. Inter is preferred when bundled or available.
Headings use a clear size hierarchy. Quantities and numeric values use tabular, right-aligned
presentation where tables require it.

## Layout

The main window has a fixed persistent sidebar, fixed top application bar, and central stacked
content area. The supported window minimum is 1024 by 680 pixels. Pages use 28-pixel horizontal
and 24-pixel vertical page margins.

## Reusable components

`inventra/presentation/widgets/components.py` provides primary, secondary, and destructive
buttons; search inputs; form fields; dropdowns; KPI cards; data tables; status badges;
empty states; and confirmation dialogs. `loading.py` and `toast.py` provide loading and
notification feedback.

`PageFrame` in `inventra/presentation/pages/base_page.py` defines page title/subtitle,
primary action, search/filter, and main content regions for future modules.

## Navigation

The sidebar exposes the complete workspace structure and uses an active checked state. It is
keyboard focusable and switches a central `QStackedWidget`; it does not recreate the main window.
Every future module should remain a separate page implementation registered in `MainWindow`.

## Dashboard

The overview reads real database counts and movement ledger totals. Low-stock status and
inventory valuation remain explicitly unavailable because reorder levels and valuation policy
are not implemented in the schema. Empty database states never receive fabricated values.

## Mobile dashboard

The mobile PWA uses the same Forest palette and displays a responsive, read-only dashboard.
It requests data from the development API and clearly reports disconnected, offline, and empty
states. Mobile controls do not write inventory data. The PWA shell is cached for app launch, but
API responses are not cached; dashboard data is unavailable when the API cannot be reached.

See [LOCAL_DEVELOPMENT_AND_MOBILE.md](LOCAL_DEVELOPMENT_AND_MOBILE.md) for running and viewing
the PWA from a phone.

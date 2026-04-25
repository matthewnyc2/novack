# Frontend Usability & Clarity Improvement Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Fix low resolution, poor visual flow, and missing usage instructions for NOVACK trading dashboard

**Architecture:** Progressive enhancement in 5 phases: Visual Hierarchy → Clarity → Visual Flow → Onboarding → High Resolution Rendering
**Tech Stack:** React 18, Tailwind CSS v4, CSS Grid, Viewport Meta Tags, SVG Icons

---

## ✅ ISSUES IDENTIFIED

1. ❌ Poor visual hierarchy - flat interface, no clear priority zones
2. ❌ No visual flow - user doesn't know what to do first or what's important
3. ❌ No usage instructions, onboarding, or explanatory text
4. ❌ Low rendering resolution on high DPI displays
5. ❌ Missing action states and feedback
6. ❌ No clear call-to-action hierarchy
7. ❌ Missing empty state guidance
8. ❌ No progress indicators for scan operations

---

## 📋 IMPLEMENTATION TASKS

---

### Task 1: High Resolution Foundation

**Files:**
- Modify: `src/main.jsx`
- Modify: `src/styles.css`

- [ ] **Step 1: Add proper viewport meta tag**

Insert in `index.html` `<head>`:
```html
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=2.0, minimum-scale=0.5, user-scalable=yes" />
<meta name="color-scheme" content="dark" />
<meta name="theme-color" content="#18c37e" />
```

- [ ] **Step 2: Enable high resolution rendering**

Add to root styles:
```css
:root {
  -webkit-font-smoothing: subpixel-antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-rendering: optimizeLegibility;
  image-rendering: crisp-edges;
  shape-rendering: geometricPrecision;
  zoom: 1;
}

/* High DPI scaling */
@media (-webkit-min-device-pixel-ratio: 2), (min-resolution: 192dpi) {
  :root {
    image-rendering: -webkit-optimize-contrast;
  }
}
```

- [ ] **Step 3: Fix container dimensions**

Update shell grid:
```css
.shell {
  display: grid;
  grid-template-columns: 300px minmax(0, 1fr) 380px;
  min-height: 100dvh;
  height: 100dvh;
  overflow: hidden;
}
```

- [ ] **Step 4: Commit**
```bash
git add src/main.jsx src/styles.css index.html
git commit -m "ui: add high resolution rendering foundation"
```

---

### Task 2: Visual Hierarchy & Weight System

**Files:**
- Modify: `src/styles.css`
- Modify: `src/main.jsx`

- [ ] **Step 1: Add typography scale**

```css
:root {
  --font-size-xs: 0.70rem;
  --font-size-sm: 0.82rem;
  --font-size-base: 0.95rem;
  --font-size-lg: 1.1rem;
  --font-size-xl: 1.35rem;
  --font-size-2xl: 1.8rem;
  --font-size-3xl: 2.5rem;
  
  --font-weight-light: 300;
  --font-weight-normal: 450;
  --font-weight-medium: 550;
  --font-weight-semibold: 650;
  --font-weight-bold: 750;
  --font-weight-extrabold: 850;
}
```

- [ ] **Step 2: Add elevation system**

```css
:root {
  --elevation-0: transparent;
  --elevation-1: 0 1px 3px rgba(0,0,0,0.12), 0 1px 2px rgba(0,0,0,0.24);
  --elevation-2: 0 3px 6px rgba(0,0,0,0.16), 0 3px 6px rgba(0,0,0,0.23);
  --elevation-3: 0 10px 20px rgba(0,0,0,0.19), 0 6px 6px rgba(0,0,0,0.23);
  --elevation-4: 0 14px 28px rgba(0,0,0,0.25), 0 10px 10px rgba(0,0,0,0.22);
}
```

- [ ] **Step 3: Update element weights**

Primary action:
```css
.primaryAction {
  font-weight: var(--font-weight-semibold);
  font-size: var(--font-size-base);
  letter-spacing: 0.02em;
  box-shadow: var(--elevation-2);
}

.primaryAction:hover {
  box-shadow: var(--elevation-3);
}
```

Sidebar panels:
```css
.sidebarSection {
  box-shadow: var(--elevation-1);
}

.sidebarSection:hover {
  box-shadow: var(--elevation-2);
}
```

- [ ] **Step 4: Commit**
```bash
git add src/styles.css
git commit -m "ui: implement visual hierarchy and weight system"
```

---

### Task 3: Visual Flow & Action Priority

**Files:**
- Modify: `src/main.jsx`
- Modify: `src/styles.css`

- [ ] **Step 1: Add primary action emphasis**

```css
.primaryAction {
  position: relative;
  overflow: hidden;
}

.primaryAction::before {
  content: '';
  position: absolute;
  top: 0;
  left: -100%;
  width: 100%;
  height: 100%;
  background: linear-gradient(90deg, transparent, rgba(255,255,255,0.15), transparent);
  transition: left 0.5s ease;
}

.primaryAction:hover::before {
  left: 100%;
}
```

- [ ] **Step 2: Add visual flow indicators**

Add progress ring around run scan button:
```css
.scanning {
  position: relative;
}

.scanning::after {
  content: '';
  position: absolute;
  top: -4px;
  left: -4px;
  right: -4px;
  bottom: -4px;
  border-radius: 12px;
  border: 2px solid var(--color-primary);
  border-top-color: transparent;
  animation: spin 1s linear infinite;
}
```

- [ ] **Step 3: Add section focal points**

```css
.chartArea {
  box-shadow: var(--elevation-3);
  border: 1px solid var(--color-border-light);
}
```

- [ ] **Step 4: Commit**
```bash
git add src/main.jsx src/styles.css
git commit -m "ui: implement visual flow and action priority"
```

---

### Task 4: Onboarding & Usage Instructions

**Files:**
- Modify: `src/main.jsx`
- Create: `src/components/OnboardingOverlay.jsx`

- [ ] **Step 1: Create onboarding overlay component**

```jsx
function OnboardingOverlay({ onDismiss }) {
  return (
    <div className="onboardingOverlay">
      <div className="onboardingCard">
        <h2>Welcome to NOVACK</h2>
        <p className="onboardingStep">
          <span className="stepNumber">1</span>
          Search and follow symbols from the sidebar
        </p>
        <p className="onboardingStep">
          <span className="stepNumber">2</span>
          Select a symbol to view its chart and indicators
        </p>
        <p className="onboardingStep">
          <span className="stepNumber">3</span>
          Click <strong>Run scan</strong> to analyze patterns and opportunities
        </p>
        <p className="onboardingStep">
          <span className="stepNumber">4</span>
          View real-time prediction market opportunities in the Markets tab
        </p>
        <button 
          type="button" 
          className="primaryAction"
          onClick={onDismiss}
        >
          Get Started
        </button>
      </div>
    </div>
  );
}
```

- [ ] **Step 2: Add to App component**

```jsx
const [showOnboarding, setShowOnboarding] = useState(() => {
  return !localStorage.getItem('novack.onboarding.complete');
});

const dismissOnboarding = () => {
  localStorage.setItem('novack.onboarding.complete', 'true');
  setShowOnboarding(false);
};
```

Render at end of return:
```jsx
{showOnboarding && <OnboardingOverlay onDismiss={dismissOnboarding} />}
```

- [ ] **Step 3: Add styles**

```css
.onboardingOverlay {
  position: fixed;
  inset: 0;
  background: rgba(0,0,0,0.85);
  backdrop-filter: blur(8px);
  z-index: 2000;
  display: grid;
  place-items: center;
  padding: var(--space-xl);
}

.onboardingCard {
  max-width: 520px;
  background: var(--color-surface-elevated);
  border-radius: 16px;
  padding: var(--space-3xl);
  border: 1px solid var(--color-border);
  box-shadow: var(--elevation-4);
}

.onboardingStep {
  display: flex;
  align-items: flex-start;
  gap: var(--space-lg);
  margin: var(--space-lg) 0;
  padding: var(--space-md) 0;
}

.stepNumber {
  display: grid;
  place-items: center;
  width: 28px;
  height: 28px;
  border-radius: 50%;
  background: var(--color-primary-light);
  color: var(--color-primary-accent);
  font-weight: var(--font-weight-bold);
  font-size: var(--font-size-sm);
  flex-shrink: 0;
}
```

- [ ] **Step 4: Commit**
```bash
git add src/main.jsx src/components/OnboardingOverlay.jsx src/styles.css
git commit -m "ui: add onboarding overlay and usage instructions"
```

---

### Task 5: Scan State Indicators & Feedback

**Files:**
- Modify: `src/main.jsx`
- Modify: `src/styles.css`

- [ ] **Step 1: Add scan state tracking**

```jsx
const [scanState, setScanState] = useState('idle'); // idle, scanning, complete, error
```

- [ ] **Step 2: Update run scan handler**

```jsx
const runScan = async () => {
  setScanState('scanning');
  
  try {
    // Actual scan logic will go here
    await new Promise(resolve => setTimeout(resolve, 2000));
    setScanState('complete');
    setTimeout(() => setScanState('idle'), 1500);
  } catch {
    setScanState('error');
  }
};
```

- [ ] **Step 3: Update button render**

```jsx
<button 
  type="button" 
  className={`primaryAction ${scanState === 'scanning' ? 'scanning' : ''}`}
  onClick={runScan}
  disabled={scanState === 'scanning'}
>
  {scanState === 'scanning' ? (
    <LoaderCircle size={16} className="spinner" />
  ) : (
    <Play size={16} />
  )}
  {scanState === 'scanning' ? 'Scanning...' : scanState === 'complete' ? 'Scan Complete' : 'Run scan'}
</button>
```

- [ ] **Step 4: Commit**
```bash
git add src/main.jsx src/styles.css
git commit -m "ui: add scan state indicators and user feedback"
```

---

### Task 6: Enhanced Empty States with Guidance

**Files:**
- Modify: `src/main.jsx`
- Modify: `src/styles.css`

- [ ] **Step 1: Update empty watchlist state**

```jsx
{followedRows.length === 0 && !tickersQuery.isLoading && (
  <div className="stateBlock">
    <div className="emptyStateIcon">
      <Plus size={24} />
    </div>
    <h3>No symbols followed</h3>
    <p>Search for symbols above and click the + button to add them to your watchlist.</p>
  </div>
)}
```

- [ ] **Step 2: Update empty search results**

```jsx
{!symbolsQuery.isLoading && query.trim() && searchResults.length === 0 ? (
  <div className="stateBlock">
    <div className="emptyStateIcon">
      <Search size={24} />
    </div>
    <h3>No matching symbols</h3>
    <p>Try searching for common symbols like BTC, ETH, SOL, or DOT.</p>
  </div>
) : null}
```

- [ ] **Step 3: Add inline hints**

```css
.stateBlock h3 {
  color: var(--color-text);
  font-weight: var(--font-weight-semibold);
  margin: var(--space-md) 0 var(--space-sm);
}

.stateBlock p {
  color: var(--color-text-muted);
  line-height: 1.5;
  margin: 0;
}
```

- [ ] **Step 4: Commit**
```bash
git add src/main.jsx src/styles.css
git commit -m "ui: enhance empty states with guidance and hints"
```

---

### Task 7: Visual Polish & Layout Refinements

**Files:**
- Modify: `src/styles.css`

- [ ] **Step 1: Add depth and layering**

```css
.sidebar {
  z-index: 10;
}

.workspace {
  z-index: 5;
}

.inspector {
  z-index: 10;
}

.chartArea {
  z-index: 1;
}
```

- [ ] **Step 2: Improve contrast ratios**

```css
:root {
  --color-text: #f0f7f3;
  --color-text-secondary: #e0ebe4;
  --color-text-muted: #9ab5a7;
}
```

- [ ] **Step 3: Add micro-interactions**

```css
* {
  transition: 
    background-color 120ms ease,
    border-color 120ms ease,
    color 120ms ease,
    box-shadow 120ms ease,
    transform 120ms ease;
}
```

- [ ] **Step 4: Commit**
```bash
git add src/styles.css
git commit -m "ui: final visual polish and layout refinements"
```

---

## ✅ VALIDATION CHECKLIST

After implementation, verify:

- [ ] Text remains sharp at 200% scaling on 4K displays
- [ ] Visual hierarchy is clear - primary action draws eye first
- [ ] User flow is obvious and guided
- [ ] Onboarding appears on first visit
- [ ] All states have proper feedback (hover, active, loading, error)
- [ ] Empty states provide clear next actions
- [ ] Scan button shows proper progress indicator
- [ ] All text is readable with minimum 4.5:1 contrast ratio
- [ ] Layout remains stable across window resizes

---

> Plan complete and saved to `docs/frontend-usability-improvement-plan.md`. Two execution options:
> 
> **1. Subagent-Driven (recommended)** - I dispatch a fresh subagent per task, review between tasks, fast iteration
> 
> **2. Inline Execution** - Execute tasks in this session using executing-plans, batch execution with checkpoints
> 
> Which approach?
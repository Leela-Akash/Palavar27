# CloudStrike Phase 2 - Complete Testing Guide

## Prerequisites
```bash
# Ensure all dependencies are installed
pip install -r requirements.txt

# Run the application
python main.py
```

---

## Test Plan - All Features

### ✅ Test 1: Application Launch
**Steps:**
1. Run `python main.py`
2. Verify window opens with minimum size 1400x800
3. Check sidebar shows: Dashboard, Cloud Setup, Attack Paths, Findings
4. Verify header shows "Dashboard" title

**Expected Result:**
- Application launches without errors
- Professional cyberpunk UI with neon colors
- All navigation elements visible

---

### ✅ Test 2: Dashboard - First Launch (Onboarding)
**Steps:**
1. Delete `scan_history.json` if exists
2. Restart application
3. Observe dashboard content

**Expected Result:**
- Onboarding card appears centered
- Shows "Welcome to CloudStrike" with 3-step guide
- "Connect Cloud Account" button visible
- Click button → navigates to Cloud Setup page

---

### ✅ Test 3: Dashboard - After Scan (Normal View)
**Steps:**
1. Ensure scan_history.json exists with data
2. View dashboard

**Expected Result:**
- 4 metric cards: Security Score, Risk Level, Total Findings, Attack Paths
- Progress Tracker showing workflow steps (✓ for completed)
- Quick Actions card with 3 buttons
- Risk Distribution bar
- Recent Activity feed
- Scan History stats

---

### ✅ Test 4: Security Score Breakdown Drawer
**Steps:**
1. Click "Security Score" card on dashboard
2. Observe right drawer

**Expected Result:**
- Right drawer slides open from right
- Shows "Security Score Breakdown" title
- 4 categories with progress bars:
  - IAM Security
  - Logging & Monitoring
  - Network Exposure
  - Storage Security
- Color-coded bars (green ≥80, yellow ≥60, red <60)
- Explanation text at bottom
- Close button (✕) works

---

### ✅ Test 5: Quick Actions Card
**Steps:**
1. On dashboard, locate Quick Actions card
2. Click "🚀 Run Scan" → should navigate to Cloud Setup
3. Click "🔥 Review Critical Issues" → should navigate to Findings
4. Click "📄 Export Report" → should navigate to Findings

**Expected Result:**
- All 3 buttons navigate correctly
- Buttons have hover effects
- GlowButton styling applied

---

### ✅ Test 6: Progress Tracker
**Steps:**
1. View dashboard Progress Tracker
2. Check step indicators

**Expected Result:**
- 4 steps shown: Connect Cloud → Run Scan → Review Findings → Fix Issues
- Completed steps show ✓ with green border
- Pending steps show number with gray border
- Arrow connectors between steps

---

### ✅ Test 7: Cloud Setup Page
**Steps:**
1. Navigate to Cloud Setup (Ctrl+2 or click sidebar)
2. View AWS/Azure/GCP tabs
3. Enter test credentials in AWS tab:
   - Access Key: `test_key`
   - Secret Key: `test_secret`
   - Region: `us-east-1`

**Expected Result:**
- Wizard-style interface
- 3 tabs for cloud providers
- Input fields with placeholders
- "🚀 Launch Security Scan" button at bottom
- Clear buttons work

---

### ✅ Test 8: Scan Log Drawer (Live Scanning)
**Steps:**
1. On Cloud Setup page, enter AWS credentials
2. Click "🚀 Launch Security Scan"
3. Observe right drawer

**Expected Result:**
- Right drawer opens immediately (non-blocking)
- Shows "🔍 Security Scan in Progress" title
- Progress bar updates: 10% → 60% → 80% → 90% → 100%
- Live log output streams in terminal style
- Status label updates with current operation
- At 100%, "View Results →" button appears
- Can navigate to other pages while scanning
- Drawer can be closed without stopping scan

---

### ✅ Test 9: Results Summary Modal
**Steps:**
1. After scan completes, click "View Results →"
2. Observe modal dialog

**Expected Result:**
- Modal shows 4 metrics in grid
- Security Score with color coding
- Risk Level badge
- Total Findings count
- Attack Paths count
- Two navigation buttons: "View Attack Paths" and "View Findings"
- Buttons navigate to respective pages

---

### ✅ Test 10: Attack Paths Page - Empty State
**Steps:**
1. Delete scan_history.json
2. Navigate to Attack Paths (Ctrl+3)

**Expected Result:**
- Empty state shows ⚔️ icon
- Message: "No Attack Paths Yet"
- Explanation text
- "🚀 Launch Security Scan" button
- Button navigates to Cloud Setup

---

### ✅ Test 11: Attack Paths Page - With Data
**Steps:**
1. Complete a scan
2. Navigate to Attack Paths
3. View attack cards

**Expected Result:**
- Attack cards displayed
- Each card shows:
  - Attack title
  - Severity and cloud badges
  - Attack chain steps (numbered)
  - Impact description
  - "💡 Click to view MITRE ATT&CK timeline" hint
- Hover shows pointer cursor

---

### ✅ Test 12: Attack Timeline Drawer (MITRE ATT&CK)
**Steps:**
1. On Attack Paths page, click any attack card
2. Observe right drawer

**Expected Result:**
- Right drawer opens with "Attack Path Timeline" title
- Shows attack name and impact badge
- Timeline steps displayed vertically
- Each step shows:
  - Step number
  - Description
  - 🎯 MITRE ATT&CK tactic badge (e.g., "Reconnaissance", "Initial Access")
- Left border color coding
- Close button works

---

### ✅ Test 13: Findings Page - Empty State
**Steps:**
1. Delete scan_history.json
2. Navigate to Findings (Ctrl+4)

**Expected Result:**
- Empty state shows 📋 icon
- Message: "No Security Findings Yet"
- Explanation text
- "🚀 Launch Security Scan" button

---

### ✅ Test 14: Findings Page - With Data
**Steps:**
1. Complete a scan
2. Navigate to Findings

**Expected Result:**
- Executive summary cards (4 cards)
- Risk Distribution bar with severity counts
- Findings table with columns: Severity, Service, Finding, Risk, Fix
- Export JSON and Export PDF buttons (top right)

---

### ✅ Test 15: Clickable Risk Distribution Chips
**Steps:**
1. On Findings page, locate Risk Distribution bar
2. Click "Critical" chip
3. Observe findings table
4. Click "Critical" again

**Expected Result:**
- First click: Critical chip highlights with colored border/background
- Findings table filters to show only Critical findings
- Second click: Filter clears, chip returns to normal
- All findings shown again
- Works for all severity levels: Critical, High, Medium, Low

---

### ✅ Test 16: Expandable Findings Table Rows
**Steps:**
1. On Findings page, click any finding row
2. Observe row expansion
3. Click row again

**Expected Result:**
- First click: Row expands inline
- Shows ▼ indicator
- Expanded section displays:
  - Full description
  - CLI Fix section with code snippet
  - "📋 Copy CLI" button
  - Terraform Fix section with code snippet
  - "📋 Copy Terraform" button
- Second click: Row collapses
- Shows ▶ indicator

---

### ✅ Test 17: Copy Remediation Scripts
**Steps:**
1. Expand a finding row
2. Click "📋 Copy CLI" button
3. Paste into text editor (Ctrl+V)
4. Click "📋 Copy Terraform" button
5. Paste into text editor

**Expected Result:**
- CLI script copied to clipboard
- Toast notification: "Copied to clipboard!"
- Terraform script copied to clipboard
- Toast notification appears again
- Scripts paste correctly

---

### ✅ Test 18: Keyboard Shortcuts
**Steps:**
1. Press Ctrl+1 → Dashboard
2. Press Ctrl+2 → Cloud Setup
3. Press Ctrl+3 → Attack Paths
4. Press Ctrl+4 → Findings
5. Press F1 → Help dialog
6. On Findings page, press Ctrl+E → Export JSON

**Expected Result:**
- All shortcuts navigate correctly
- Help dialog shows shortcuts reference
- Export triggers file save dialog

---

### ✅ Test 19: Help Dialog
**Steps:**
1. Click "?" button in header (or press F1)
2. Review help content

**Expected Result:**
- Modal dialog opens
- Shows keyboard shortcuts table
- Shows quick tips
- Shows typical workflow guide
- Close button works

---

### ✅ Test 20: Export Reports
**Steps:**
1. On Findings page with data
2. Click "Export JSON"
3. Choose save location
4. Click "Export PDF"
5. Choose save location

**Expected Result:**
- JSON file saves with scan results
- PDF file generates with:
  - Cover page
  - Executive summary
  - Risk distribution
  - Detailed findings
  - Attack paths
  - Remediation guidance
- Toast notifications confirm saves

---

### ✅ Test 21: Toast Notifications
**Steps:**
1. Trigger various actions:
   - Start scan
   - Complete scan
   - Copy to clipboard
   - Export reports
   - Connect cloud

**Expected Result:**
- Toast appears bottom-right
- Shows relevant message
- Auto-dismisses after 3 seconds
- Multiple toasts stack vertically

---

### ✅ Test 22: Right Drawer - Multiple Contexts
**Steps:**
1. Click Security Score card → drawer shows breakdown
2. Close drawer
3. Click attack card → drawer shows timeline
4. Close drawer
5. Start scan → drawer shows logs

**Expected Result:**
- Drawer content changes based on context
- Previous content cleared properly
- No memory leaks or stale widgets
- Smooth transitions

---

### ✅ Test 23: Responsive Behavior
**Steps:**
1. Resize window to minimum (1400x800)
2. Resize to larger size
3. Check all pages

**Expected Result:**
- Layout adapts properly
- No overlapping elements
- Scrollbars appear when needed
- Drawer width adjusts (35% of window)

---

### ✅ Test 24: Navigation Flow
**Steps:**
1. Dashboard → Click metric card → Drawer opens
2. Dashboard → Quick Actions → Navigate
3. Cloud Setup → Scan → Results → Navigate
4. Attack Paths → Click card → Drawer opens
5. Findings → Filter → Expand rows

**Expected Result:**
- All navigation paths work
- No broken links
- State preserved correctly
- Smooth transitions

---

### ✅ Test 25: Error Handling
**Steps:**
1. Enter invalid AWS credentials
2. Start scan
3. Observe error handling

**Expected Result:**
- Scan logs show authentication failure
- Toast notification shows error
- Application doesn't crash
- Can retry with correct credentials

---

## Performance Checks

### Memory
- Monitor memory usage during scan
- Check for memory leaks after multiple scans
- Verify widgets are properly deleted

### Responsiveness
- UI remains responsive during scan (non-blocking)
- Drawer animations smooth (60fps)
- Table rendering fast (<100ms for 50 rows)

### Stability
- No crashes during normal operation
- No Qt warnings in console (except harmless box-shadow)
- All signals/slots connected properly

---

## Visual Checks

### Design System Compliance
- ✅ Colors: PRIMARY (#00ffd5), ACCENT (#ff3c7e)
- ✅ Spacing: 8px system (4, 8, 16, 24, 32, 48)
- ✅ Typography: Segoe UI for UI, JetBrains Mono for code
- ✅ Borders: Consistent radius and colors
- ✅ Hover states: All interactive elements

### Accessibility
- ✅ Tooltips on all buttons
- ✅ Keyboard navigation works
- ✅ Color contrast sufficient
- ✅ Clear visual feedback

---

## Regression Testing

After any code changes, verify:
1. All 7 Phase 2 features still work
2. Original features (Phase 1) still work
3. No new console errors
4. Performance unchanged

---

## Bug Report Template

If you find issues:

```
**Feature:** [Feature name]
**Steps to Reproduce:**
1. 
2. 
3. 

**Expected:** [What should happen]
**Actual:** [What actually happened]
**Console Errors:** [Any errors in console]
**Screenshot:** [If applicable]
```

---

## Success Criteria

All tests pass ✅ = Phase 2 implementation successful!

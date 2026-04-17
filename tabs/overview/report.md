# Overview Tab — Exploration Report

**App:** Legacy_new_per... (ID: `254718cda2c18c13`)  
**Region:** US  
**URL:** `https://app.cometchat-staging.com/app/254718cda2c18c13/overview`  
**Date:** April 15, 2026  

---

## 1. Page Layout

The Overview page serves as the main dashboard for the app. It is divided into the following sections:

- Top action bar (Get Help, App Credentials, Documentation)
- Get Started / Integrate cards
- Usage stats (current billing cycle)
- Operational Data (current month) with charts
- Credentials summary
- Quick Links

---

## 2. Top Action Bar

| Button | Behavior | Navigates To |
|---|---|---|
| Get Help | Opens help widget / external link | Same page |
| App Credentials | Navigates to credentials page | `/app/254718cda2c18c13/credentials` |
| Documentation | Opens external docs link | Same page (new tab) |
| Refresh | Refreshes usage/operational data | Same page |

---

## 3. Get Started / Integrate Section

Four product cards linking to integration guides:

| Product | Description |
|---|---|
| Chat & Messaging | Real-time user to user & group chats |
| Voice & Video Calling | In-app calling & conferencing |
| AI Agents | Full stack AI Agents for your app |
| BYO Agents | Integrate an existing AI agent |

---

## 4. Usage (Current Billing Cycle)

| Metric | Current | Limit |
|---|---|---|
| MAU (Monthly Active Users) | 0 | 10,000 |
| PCC (Peak Concurrent Connections) | 0 | 500 |
| Voice Minutes | 0 | 0 |
| Video Minutes | 0 | 0 |

---

## 5. Operational Data (Current Month)

| Metric | Value |
|---|---|
| Users active this month | 0 |
| Voice minutes today | 0 |
| Video minutes today | 0 |
| Recording minutes today | 0 |

### Charts (all showing "No usage as yet"):
- Peak Concurrent Connections (Past 30 days)
- Monthly Active Users (Past 3 months)
- Voice Minutes (Past 30 days)
- Video Minutes (Past 30 days)
- Recording Minutes (Past 30 days)

---

## 6. Credentials Section

| Field | Value |
|---|---|
| App ID | `254718cda2c18c13` |
| Region | US |
| Auth Key | `********` (masked) |

**"View All" link** navigates to `/app/254718cda2c18c13/credentials` which shows:
- Auth Keys table (Name, Created Date, Key)
  - Auth Key — Created Feb 17, 2026
- REST API Keys table (Name, Created Date, Key)
  - Rest API Key — Created Feb 17, 2026
- "Add Key" buttons for both Auth Keys and REST API Keys

---

## 7. Quick Links

| Link | Description |
|---|---|
| Create Support Ticket | Get help from our support team |
| Developer Docs | Browse comprehensive product docs |
| API Docs | Detailed API references and usage guides |
| Sample Apps | Explore ready-to-use app examples on GitHub |
| Help Center | Find solutions and troubleshooting guides |
| Slack Support | Join a shared Slack channel with CometChat engineers |
| Community | Connect and collaborate with developers |
| Product Updates | Stay informed on new features & improvements |
| Product Feedback | Share your thoughts on how to improve the product |
| Status Page | Check real-time system status and maintenance info |

---

## 8. Sidebar Navigation (Full)

### GENERAL
- Overview
- User & Groups

### PRODUCTS
- Chat & Messaging → Get Started / Integrate, Logs, Features, Moderation, Analytics & Insights, Settings
- Voice & Video Calls → Get Started / Integrate, Logs, Insights
- AI Agents
- BYO Agents

### PLATFORM FEATURES
- Moderation → Get Started / Integrate, Logs, Settings
- Notification Engine
- Analytics & Insights

### ACCOUNT
- Application → Credentials, Webhooks, Webhooks (Legacy), Team Members, Plans & Billing, Settings
- Profile

---

## 9. Interactive Elements Summary

| Type | Count | Details |
|---|---|---|
| Buttons | 4 | Get Help, App Credentials, Documentation, Refresh |
| Links | 3 | Overview, Analytics & Insights, View All (Credentials) |
| Input Fields | 8 | Radio buttons (for tab switching) |
| Forms | 0 | — |
| Dropdowns | 0 | — |
| Modals/Popups | 1 | Ant Design modal on apps page (auto-dismissed) |

---

## 10. Observations

1. All usage metrics are at zero — the app has no active users or traffic.
2. Voice & Video call limits are 0/0 — calling may not be enabled on this plan.
3. The Credentials page is accessible from both the "App Credentials" button and "View All" link.
4. Auth Keys and REST API Keys are masked by default with copy functionality.
5. An Ant Design modal popup appeared on the apps listing page before navigating to the app — it was successfully dismissed.
6. "Get Help" and "Documentation" buttons open external resources (likely new tabs) without navigating away from the dashboard.

---

## 11. Screenshots

| Screenshot | Description |
|---|---|
| `screenshots/overview/01_initial_load.png` | Overview page initial state |
| `screenshots/overview/after_click_button_0.png` | After clicking "Get Help" |
| `screenshots/overview/navigated_button_1.png` | Credentials page (via App Credentials) |
| `screenshots/overview/after_click_button_2.png` | After clicking "Documentation" |
| `screenshots/overview/navigated_link_5.png` | Credentials page (via View All) |
| `screenshots/overview/99_final_state.png` | Final state of Overview page |

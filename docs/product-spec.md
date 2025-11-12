# Product Requirements Document (PRD)

## Section 1: High-Level Product Overview

### 1. Document Metadata

| Attribute | Value |
| :--- | :--- |
| **Product/Feature Name** | Simple Passcode Authentication Trial App (PAT App) |
| **Version/Iteration** | V1.0 |
| **Owner** | PRD Architect |
| **Date** | November 12, 2025 |
| **Status** | Draft |

### 2. Assumptions

The following assumptions are made to detail the requirements based on the user's high-level request:

*   **Authentication Mechanism:** The "passcode authentication" is implemented as a **One-Time Password (OTP)** or **Magic Code** sent to the user's provided email address, which the user must enter on a subsequent screen to gain access. This flow serves both registration and login.
*   **OTP Properties:** The sent OTP must be time-sensitive (e.g., valid for 5 minutes) and single-use.
*   **Infrastructure (Informational Only):** The stated technology stack (React/Vite frontend, FastAPI backend, PostgreSQL persistence, Dockerized monorepo) is accepted as the technical foundation but does not dictate functional requirements.
*   **Email Service:** A reliable email delivery service (e.g., SendGrid, AWS SES) is available and configured for sending authentication passcodes.
*   **Session Management:** Upon successful authentication, a secure session token (e.g., JWT) is generated and stored to manage the user's authenticated state.

### 3. Product Vision & Goals (The "Why")

| Element | Description |
| :--- | :--- |
| **Problem Statement** | Traditional password-based authentication often leads to poor user security (weak passwords, reuse) and high friction (forgot password flows). This project aims to assess the technical feasibility, security, and user experience of a low-friction, passwordless authentication method (OTP via email). |
| **Goals & Objectives** | **G1:** Successfully implement a secure, end-to-end OTP-based authentication flow (P0). **G2:** Achieve a P0 feature bug-free test completion rate of 95% within the first two weeks of QA testing. **G3:** Measure and establish a Time-to-Login (TTL) baseline of less than 30 seconds for a first-time user (excluding external email latency). |

### 4. Target Audience & Users (The "Who")

| Persona/User Type | Description |
| :--- | :--- |
| **Primary User** | **Internal QA & Developer Teams:** Users focused on validating the stability, security, and UX of the new authentication mechanism. |
| **Secondary User** | **Pilot Test Users:** A small, initial group of non-technical users providing qualitative feedback on the low-friction login process. |
| **Key Use Cases** | **UC 1:** A new user accesses the app, registers with their email, and successfully logs in using the received passcode. **UC 2:** A returning user accesses the app, logs in with their email, and successfully gains access to the secure content. **UC 3:** An unauthenticated user attempts to bookmark and directly access the secure page, only to be redirected to the login flow. |

### 5. Scope & Boundaries (The "What")

| Scope Area | Description |
| :--- | :--- |
| **In-Scope** | **Core Authentication Flow (OTP):** Sending, validating, and expiring the one-time passcode. **User State Management:** Creating and managing the authenticated session (token). **Page Access Control:** Public Home Page and a single authenticated-only page (`/secure`). **Single-Page UI:** A clear, simple user interface for email submission and passcode entry. |
| **Out-of-Scope** | **User Profile Management:** Changing email, managing personal details, user settings. **Alternative Authentication Methods:** Social login (Google, GitHub), traditional password login, multi-factor authentication (MFA). **Advanced Account Features:** Account deletion, dedicated 'Forgot Password' flow (as the core login *is* the recovery). **Email Template Customization:** Basic text-only authentication email template is sufficient for V1.0. |

### 6. Success Metrics & Release Criteria (The "How to Measure")

| Category | Metric/Criteria | Definition |
| :--- | :--- | :--- |
| **KPIs** | **Successful Login Rate (SLR)** | Percentage of initiated login attempts (passcode requested) that result in a successful authenticated session. Target: > 90%. |
| **KPIs** | **Time-to-Login (TTL)** | Time elapsed from the user submitting their email to being redirected to the `/secure` page. Target: Baseline < 30 seconds (excluding email delivery latency). |
| **Launch Criteria** | **Core Loop Functional** | The entire flow (submit email $\rightarrow$ receive passcode $\rightarrow$ enter passcode $\rightarrow$ access secure page) must be fully functional and tested. |
| **Launch Criteria** | **Access Control Validated** | The `/secure` page must be reliably inaccessible without a valid session token. |

---

## Section 2: Detailed Requirements Breakdown

### 1. Epics

| Epic Title | Epic Goal | Priority |
| :--- | :--- | :--- |
| **E1: Passcode Authentication Core Flow** | Enable users to securely register and log in via email and a time-sensitive One-Time Passcode (OTP). | P0-Critical |
| **E2: User State & Session Management** | Implement backend logic and session handling to securely manage authenticated users and restrict access to the secure page. | P1-High |
| **E3: Frontend User Experience & Navigation** | Provide a clear, simple interface for the authentication flow and navigation between public and secure content. | P1-High |

### 2. User Stories & Acceptance Criteria

#### Epic E1: Passcode Authentication Core Flow (P0-Critical)

| User Story | Acceptance Criteria (ACs) |
| :--- | :--- |
| **US 1.1: Initiate Authentication** As a user, I want to enter my email on the home page so that I can begin the login/registration process. | **AC 1:** GIVEN the user is on the home/login page, WHEN they enter a syntactically valid email and click 'Send Passcode', THEN a confirmation message is displayed, and the backend initiates sending the OTP. **AC 2:** GIVEN the user enters a syntactically invalid email (e.g., missing '@'), WHEN they click 'Send Passcode', THEN an inline error message is displayed, and no request is sent to the backend. **AC 3:** GIVEN the backend is notified, WHEN the request is for a new or existing email, THEN the system generates a unique OTP and sends it to the provided address without revealing the user's registration status. |
| **US 1.2: Receive & Enter Passcode** As a user, I want to enter the received passcode so that I can complete the authentication and gain access to the secure area. | **AC 1:** GIVEN the user is on the passcode entry screen, WHEN they enter the correct OTP and submit it, THEN the backend validates the OTP, creates a session token, and redirects the user to the `/secure` page. **AC 2:** GIVEN the user enters an incorrect OTP, WHEN they submit the form, THEN an error message 'Invalid Passcode' is displayed, and the user remains on the passcode entry screen. **AC 3:** GIVEN the user enters a correct OTP that has expired (e.g., after 5 minutes), WHEN they submit the form, THEN an error message 'Passcode Expired' is displayed, and the user is prompted to request a new passcode. |
| **US 1.3: Logout** As an authenticated user, I want a clear way to log out so that I can end my session and protect my data. | **AC 1:** GIVEN the user is on the `/secure` page, WHEN they click the 'Logout' button, THEN the frontend securely invalidates the session token, and the user is redirected to the public home page. |

#### Epic E2: User State & Session Management (P1-High)

| User Story | Acceptance Criteria (ACs) |
| :--- | :--- |
| **US 2.1: Protect Secure Route** As a security mechanism, I want the `/secure` page to be inaccessible without a valid session token so that I can enforce authenticated access. | **AC 1:** GIVEN a user is not authenticated (no valid session token), WHEN they attempt to access the `/secure` route directly, THEN the user is redirected to the home/login page. **AC 2:** GIVEN a user's session token is valid and not expired, WHEN they access the `/secure` route, THEN the secure content is displayed without a prompt for login. **AC 3:** GIVEN an invalid or expired session token, WHEN the user attempts an API request to a secure backend endpoint, THEN the API returns an HTTP 401 Unauthorized status code. |
| **US 2.2: Backend User Persistence** As a system, I want to store user emails securely so that I can recognize returning users and manage their authentication status. | **AC 1:** GIVEN a successful registration, WHEN the user's email is stored in the PostgreSQL database, THEN the email is stored using appropriate normalization (e.g., lowercase). **AC 2:** GIVEN a user attempts to authenticate (US 1.1), WHEN the email exists in the database, THEN the system proceeds with sending the OTP without explicitly revealing the pre-existing user status. |

#### Epic E3: Frontend User Experience & Navigation (P1-High)

| User Story | Acceptance Criteria (ACs) |
| :--- | :--- |
| **US 3.1: Public Home Page** As a user, I want to see a clear, welcoming public page so that I understand the app's purpose and can initiate the login/registration process. | **AC 1:** GIVEN the user is unauthenticated, WHEN they visit the root URL (`/`), THEN the home page content is displayed, featuring the main 'Enter Email' authentication form. **AC 2:** GIVEN the user is authenticated, WHEN they visit the root URL (`/`), THEN the user is automatically redirected to the `/secure` page. |
| **US 3.2: Secure Page Content** As an authenticated user, I want to see content proving I am logged in so that I can confirm my access. | **AC 1:** GIVEN the user is on the `/secure` page, WHEN the page loads, THEN it displays a success message, their authenticated email address, and a visible 'Logout' button. |
| **US 3.3: Loading/Feedback States** As a user, I want clear visual feedback during asynchronous actions so that I know the system is processing my request. | **AC 1:** GIVEN the user submits their email, WHEN the backend is processing the request, THEN the 'Send Passcode' button is disabled and displays a 'Sending...' or spinner state. **AC 2:** GIVEN a backend error occurs (e.g., email service failure), WHEN the response is received, THEN an appropriate, non-technical error message is displayed on the screen. |

### 3. Non-Functional Requirements (NFRs)

| Category | Requirement | Priority |
| :--- | :--- | :--- |
| **Security** | **Data Protection:** All API communication (frontend $\leftrightarrow$ backend) must be enforced via HTTPS/TLS to prevent interception of emails and session tokens. | P0-Critical |
| **Security** | **Session Tokens:** Session tokens (e.g., JWTs) must be cryptographically signed, have a short expiration time (e.g., 60 minutes), and be stored securely (e.g., HTTP-only cookies). | P0-Critical |
| **Performance** | **API Latency:** Authentication API endpoints (sending OTP, validating OTP) must respond in under 500ms for 99% of requests, excluding external email delivery time. | P1-High |
| **Reliability** | **Email Delivery:** The email service integration must implement basic retry logic for sending the OTP in case of transient failures, ensuring a highly reliable delivery rate. | P1-High |
| **Scalability** | **Concurrency:** The FastAPI backend must be configured to handle at least 50 concurrent authentication requests per second without significant degradation in performance. | P2-Medium |
| **Maintainability** | **Code Structure:** All application code must reside within the designated monorepo, following established best practices for the chosen technologies (React, FastAPI). | P1-High |